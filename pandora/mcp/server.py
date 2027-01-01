"""MCP server exposing Pandora's skills, policy engine, state, and
attack-path graph analysis as MCP tools.

Architecture: all real logic lives in PandoraMCPService (plain Python,
fully unit-testable with pytest, no MCP transport required). The
@server.tool()-decorated functions below are thin wrappers that
delegate to it. This keeps PolicyEngine / ApprovalManager (CLI) exactly
as-is; the only new enforcement surface is MCPApprovalGate, which is a
separate, non-blocking approval_manager implementation used only for
this MCP entry point.

Security note: PandoraMCPService.run_skill performs is_agent_allowed /
is_action_allowed / is_target_allowed checks itself, explicitly, before
invoking any skill. This is necessary because Agent.run_skill /
Skill.execute() never perform generic scope checks - existing CLI call
sites are safe only because they pre-vet targets (recon/web agents
iterate config.scope.allowed_targets; cloud/ad/downloader agents call
enforce_policy per item). An MCP tool accepts an arbitrary
caller-supplied target string, so it must close that gap itself rather
than relying on Agent.run_skill, which is left unmodified.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path
from typing import Any

from ..config import PandoraConfig
from ..core.workspace import WorkspaceManager
from ..exceptions import ApprovalDenied, ApprovalPending, PolicyViolation
from ..graph.builder import GraphBuilder
from ..graph.pathfinder import PathFinder
from ..graph.scorer import PathScorer
from ..policy import PolicyEngine
from ..skills.defaults import register_default_skills
from ..skills.registry import SkillRegistry
from ..state import Finding, PandoraState
from .approval_gate import MCPApprovalGate


class PandoraMCPService:
    """Non-transport-specific service backing the Pandora MCP server.

    Owns its own PolicyEngine/PandoraState/WorkspaceManager/SkillRegistry
    instances, wired against an MCPApprovalGate rather than the CLI's
    interactive ApprovalManager. Intended to be constructed once per MCP
    server process (one engagement per server instance, matching the
    orchestrator's own model).
    """

    def __init__(self, config: PandoraConfig, state_path: str | Path | None = None):
        self.config = config
        self.workspace = WorkspaceManager(config.runtime.workspace)

        approval_audit_path = Path(config.runtime.log_dir) / "mcp_approvals.jsonl"
        self.approval_gate = MCPApprovalGate(approval_audit_path)

        self.policy = PolicyEngine(
            config.scope,
            approval_manager=self.approval_gate,
            approval_config=config.approvals,
        )

        self.state_path = Path(state_path) if state_path else None
        if self.state_path and self.state_path.exists():
            self.state = PandoraState.load(self.state_path)
        else:
            self.state = PandoraState(engagement=config.engagement)

        self.skill_registry = SkillRegistry()
        register_default_skills(self.skill_registry)

        # The agent name under which MCP-driven skill execution is
        # attributed for policy/audit purposes. Operators can scope this
        # like any other agent via scope.allowed_agents.
        self.agent_name = "mcp"

    # ------------------------------------------------------------------
    # Skill introspection and execution
    # ------------------------------------------------------------------

    def list_skills(self) -> list[dict[str, Any]]:
        return [
            {
                "name": cls.name,
                "description": cls.description,
                "risk": cls.risk.value,
                "requires_approval": cls.requires_approval,
            }
            for cls in (
                self.skill_registry.get(name)
                for name in self.skill_registry.list_skills()
            )
        ]

    def run_skill(self, skill_name: str, target: str, **kwargs: Any) -> dict[str, Any]:
        skill_class = self.skill_registry.get(skill_name)
        if skill_class is None:
            return {
                "status": "error",
                "error": f"Skill '{skill_name}' not found in registry",
            }

        action_name = f"skill_{skill_name}"

        agent_decision = self.policy.is_agent_allowed(self.agent_name)
        if not agent_decision.allowed:
            return {"status": "rejected", "reason": agent_decision.reason}

        action_decision = self.policy.is_action_allowed(action_name)
        if not action_decision.allowed:
            return {"status": "rejected", "reason": action_decision.reason}

        target_decision = self.policy.is_target_allowed(target)
        if not target_decision.allowed:
            return {"status": "rejected", "reason": target_decision.reason}

        skill = skill_class()
        context = self._build_skill_context()

        try:
            result = skill.execute(target, context, **kwargs)
        except ApprovalPending as exc:
            return {
                "status": "approval_required",
                "approval_id": exc.approval_id,
                "action": exc.action,
                "target": exc.target,
                "challenge": exc.challenge,
                "message": (
                    "This action requires operator approval. Call "
                    "approve_action with this approval_id and the exact "
                    "challenge text, then call run_skill again with the "
                    "same arguments to execute it."
                ),
            }
        except ApprovalDenied as exc:
            return {"status": "denied", "reason": str(exc)}
        except PolicyViolation as exc:
            return {"status": "rejected", "reason": str(exc)}

        for finding_data in result.findings:
            self.state.add_finding(
                Finding(
                    title=f"[{self.agent_name}:{skill_name}] {finding_data.get('type', 'finding')}",
                    severity=finding_data.get("severity", "info"),
                    target=target,
                    description=finding_data.get("type", "Skill finding"),
                    evidence=finding_data,
                    remediation=finding_data.get("remediation", "Review and validate."),
                )
            )
        self.state.add_target(target)
        self._save_state()

        return {
            "status": "completed",
            "success": result.success,
            "skill_name": result.skill_name,
            "target": result.target,
            "data": result.data,
            "findings": result.findings,
            "errors": result.errors,
        }

    def _build_skill_context(self):
        from ..skills.base import SkillContext

        return SkillContext(
            engagement=self.config.engagement,
            agent=self.agent_name,
            workspace=self.workspace,
            policy=self.policy,
            state=self.state,
            config=self.config,
        )

    # ------------------------------------------------------------------
    # Approval workflow
    # ------------------------------------------------------------------

    def approve_action(self, approval_id: str, confirm_phrase: str) -> dict[str, Any]:
        try:
            pending = self.approval_gate.approve(approval_id, confirm_phrase)
        except ApprovalDenied as exc:
            return {"status": "denied", "reason": str(exc)}
        return {
            "status": "approved",
            "approval_id": pending.approval_id,
            "action": pending.action,
            "target": pending.target,
            "message": "Approved. Re-call run_skill with the same arguments to execute it.",
        }

    def deny_action(self, approval_id: str, reason: str = "operator denied") -> dict[str, Any]:
        try:
            pending = self.approval_gate.deny(approval_id, reason)
        except ApprovalDenied as exc:
            return {"status": "error", "reason": str(exc)}
        return {
            "status": "denied",
            "approval_id": pending.approval_id,
            "action": pending.action,
            "target": pending.target,
        }

    def list_pending_approvals(self) -> list[dict[str, Any]]:
        return self.approval_gate.list_pending()

    # ------------------------------------------------------------------
    # State / findings
    # ------------------------------------------------------------------

    def list_findings(self, target: str | None = None) -> list[dict[str, Any]]:
        findings = self.state.findings
        if target is not None:
            findings = [f for f in findings if f.target == target]
        return [dataclasses.asdict(f) for f in findings]

    def state_summary(self) -> dict[str, Any]:
        return {
            "engagement": self.state.engagement,
            "targets": list(self.state.targets),
            "finding_count": len(self.state.findings),
            "notes": list(self.state.notes),
        }

    # ------------------------------------------------------------------
    # Attack-path graph analysis
    # ------------------------------------------------------------------

    def attack_paths(self, top_n: int = 10) -> dict[str, Any]:
        """Replicates GraphAgent.run()'s construction order exactly:
        GraphBuilder -> PathFinder -> PathScorer, plus chokepoint
        detection, without writing findings/exports to disk (MCP callers
        get the data back directly instead).
        """
        builder = GraphBuilder()
        graph = builder.build_from_state(self.state)

        finder = PathFinder(graph, max_depth=8)
        raw_paths = finder.find_all_paths()

        scorer = PathScorer()
        scored_paths = scorer.score_all(raw_paths)

        chokepoints = finder.find_chokepoints()

        return {
            "node_count": graph.node_count(),
            "edge_count": graph.edge_count(),
            "path_count": len(scored_paths),
            "chokepoints": [
                {
                    "node_id": cp.id,
                    "label": cp.label,
                    "node_type": cp.entity_type.value,
                    "properties": cp.properties,
                }
                for cp in chokepoints[:5]
            ],
            "paths": [
                {
                    "path_id": path.id,
                    "name": path.name,
                    "description": path.description,
                    "score": path.score,
                    "severity": path.severity,
                    "exploitability": path.exploitability,
                    "depth": path.depth,
                    "tags": path.tags,
                    "mitigations": path.mitigations,
                    "nodes": [n.label for n in path.nodes],
                    "node_types": [n.entity_type.value for n in path.nodes],
                }
                for path in scored_paths[:top_n]
            ],
        }

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _save_state(self) -> None:
        if self.state_path:
            self.state.save(self.state_path)


def build_service(config_path: str | Path, state_path: str | Path | None = None) -> PandoraMCPService:
    from ..config import load_config

    config = load_config(config_path)
    return PandoraMCPService(config, state_path=state_path)


def create_mcp_server(service: PandoraMCPService):
    """Constructs the real MCPServer instance wired against `service`.

    Imported lazily so that PandoraMCPService (and everything above) can
    be imported and unit-tested without the `mcp` package installed.
    """
    from mcp.server.mcpserver import MCPServer

    server = MCPServer(name="pandora")

    @server.tool()
    def list_skills() -> list[dict[str, Any]]:
        """List every registered Pandora skill with its risk level and
        whether it requires operator approval."""
        return service.list_skills()

    @server.tool()
    def run_skill(skill_name: str, target: str, **kwargs: Any) -> dict[str, Any]:
        """Run a Pandora skill against a target. If the skill is
        high-risk, returns {"status": "approval_required", ...} instead
        of executing - call approve_action with the given approval_id
        and challenge text, then call run_skill again with the same
        arguments."""
        return service.run_skill(skill_name, target, **kwargs)

    @server.tool()
    def approve_action(approval_id: str, confirm_phrase: str) -> dict[str, Any]:
        """Grant a pending high-risk action approval. confirm_phrase must
        exactly match the challenge text returned by run_skill. This must
        be invoked by the human operator, not inferred or auto-supplied
        by the model."""
        return service.approve_action(approval_id, confirm_phrase)

    @server.tool()
    def deny_action(approval_id: str, reason: str = "operator denied") -> dict[str, Any]:
        """Deny a pending high-risk action approval."""
        return service.deny_action(approval_id, reason)

    @server.tool()
    def list_pending_approvals() -> list[dict[str, Any]]:
        """List all currently pending approval requests."""
        return service.list_pending_approvals()

    @server.tool()
    def list_findings(target: str | None = None) -> list[dict[str, Any]]:
        """List recorded findings, optionally filtered by target."""
        return service.list_findings(target)

    @server.tool()
    def state_summary() -> dict[str, Any]:
        """Summarize the current engagement: targets, finding count, notes."""
        return service.state_summary()

    @server.tool()
    def attack_paths(top_n: int = 10) -> dict[str, Any]:
        """Build the attack-path graph from recorded findings and return
        scored paths and chokepoints."""
        return service.attack_paths(top_n=top_n)

    return server


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Pandora MCP server")
    parser.add_argument("--config", required=True, help="Path to engagement config YAML")
    parser.add_argument("--state", default=None, help="Path to persist engagement state JSON")
    args = parser.parse_args()

    service = build_service(args.config, state_path=args.state)
    server = create_mcp_server(service)
    server.run()


if __name__ == "__main__":
    main()