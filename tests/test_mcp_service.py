import tempfile
import unittest
from pathlib import Path

from pandora.config import ApprovalConfig, PandoraConfig, RuntimeConfig, ScopeConfig
from pandora.exceptions import ApprovalDenied
from pandora.mcp.server import PandoraMCPService
from pandora.skills.base import Skill, SkillContext, SkillResult, SkillRisk


class _LowRiskTestSkill(Skill):
    name = "test_low_risk"
    description = "Test skill that never requires approval."
    risk = SkillRisk.LOW
    requires_approval = False

    def execute(self, target: str, context: SkillContext, **kwargs) -> SkillResult:
        context.policy.require_approval(
            f"skill_{self.name}",
            target,
            agent=context.agent,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )
        return SkillResult(
            success=True,
            skill_name=self.name,
            target=target,
            data={"probed": True},
            findings=[{"type": "low_risk_finding", "severity": "info"}],
        )


class _HighRiskTestSkill(Skill):
    name = "test_high_risk"
    description = "Test skill that always requires approval."
    risk = SkillRisk.HIGH
    requires_approval = True

    def execute(self, target: str, context: SkillContext, **kwargs) -> SkillResult:
        context.policy.require_approval(
            f"skill_{self.name}",
            target,
            agent=context.agent,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )
        return SkillResult(
            success=True,
            skill_name=self.name,
            target=target,
            data={"executed": True},
            findings=[{"type": "high_risk_finding", "severity": "critical"}],
        )


def _make_service(tmp_dir: Path, *, allowed_agents=None, allowed_targets=None, forbidden_actions=None, approval_mode="interactive"):
    scope = ScopeConfig(
        allowed_targets=allowed_targets if allowed_targets is not None else ["example.com", "10.0.0.0/8"],
        blocked_targets=[],
        allowed_agents=allowed_agents or [],
        forbidden_actions=forbidden_actions or [],
        high_risk_actions=[],
    )
    runtime = RuntimeConfig(
        workspace=str(tmp_dir / "workspace"),
        log_dir=str(tmp_dir / "logs"),
    )
    config = PandoraConfig(
        engagement="test-engagement",
        scope=scope,
        runtime=runtime,
        approvals=ApprovalConfig(mode=approval_mode),
    )
    service = PandoraMCPService(config, state_path=tmp_dir / "state.json")
    # Replace the default skill set with deterministic test skills so
    # these tests never depend on external binaries (nmap, ldapsearch,
    # impacket, etc.) being present in the environment.
    service.skill_registry._skills = {}
    service.skill_registry.register(_LowRiskTestSkill)
    service.skill_registry.register(_HighRiskTestSkill)
    return service


class TestListSkills(unittest.TestCase):
    def test_list_skills_returns_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            skills = service.list_skills()
            names = {s["name"] for s in skills}
            self.assertEqual(names, {"test_low_risk", "test_high_risk"})
            high_risk = next(s for s in skills if s["name"] == "test_high_risk")
            self.assertEqual(high_risk["risk"], "high")
            self.assertTrue(high_risk["requires_approval"])


class TestRunSkillLowRisk(unittest.TestCase):
    def test_low_risk_skill_executes_immediately(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            result = service.run_skill("test_low_risk", "example.com")
            self.assertEqual(result["status"], "completed")
            self.assertTrue(result["success"])
            self.assertEqual(result["findings"], [{"type": "low_risk_finding", "severity": "info"}])

            findings = service.list_findings()
            self.assertEqual(len(findings), 1)
            self.assertIn("example.com", service.state_summary()["targets"])

    def test_unknown_skill_returns_clean_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            result = service.run_skill("does_not_exist", "example.com")
            self.assertEqual(result["status"], "error")


class TestScopeChecks(unittest.TestCase):
    def test_out_of_scope_target_rejected_before_approval_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp), allowed_targets=["example.com"])
            result = service.run_skill("test_high_risk", "not-in-scope.example.org")
            self.assertEqual(result["status"], "rejected")
            # Proves the scope check runs before the skill (and thus the
            # approval gate) is ever reached - no pending approval exists.
            self.assertEqual(service.list_pending_approvals(), [])

    def test_forbidden_action_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp), forbidden_actions=["skill_test_low_risk"])
            result = service.run_skill("test_low_risk", "example.com")
            self.assertEqual(result["status"], "rejected")

    def test_agent_not_in_allowlist_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp), allowed_agents=["recon", "web"])
            result = service.run_skill("test_low_risk", "example.com")
            self.assertEqual(result["status"], "rejected")


class TestApprovalFlow(unittest.TestCase):
    def test_high_risk_skill_returns_pending_and_does_not_execute(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            result = service.run_skill("test_high_risk", "example.com")
            self.assertEqual(result["status"], "approval_required")
            self.assertIn("approval_id", result)
            self.assertEqual(result["action"], "skill_test_high_risk")
            self.assertEqual(result["target"], "example.com")
            # Nothing executed: no findings recorded yet.
            self.assertEqual(service.list_findings(), [])
            pending = service.list_pending_approvals()
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["approval_id"], result["approval_id"])

    def test_approve_then_rerun_executes_the_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            pending = service.run_skill("test_high_risk", "example.com")
            challenge = pending["challenge"]

            approval = service.approve_action(pending["approval_id"], challenge)
            self.assertEqual(approval["status"], "approved")

            result = service.run_skill("test_high_risk", "example.com")
            self.assertEqual(result["status"], "completed")
            self.assertTrue(result["success"])
            self.assertEqual(len(service.list_findings()), 1)

    def test_wrong_confirm_phrase_denies(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            pending = service.run_skill("test_high_risk", "example.com")

            approval = service.approve_action(pending["approval_id"], "WRONG PHRASE")
            self.assertEqual(approval["status"], "denied")

            # The pending entry is consumed by the mismatched attempt;
            # re-running must request approval again, not execute.
            self.assertEqual(service.list_pending_approvals(), [])
            result = service.run_skill("test_high_risk", "example.com")
            self.assertEqual(result["status"], "approval_required")

    def test_deny_action_removes_pending_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            pending = service.run_skill("test_high_risk", "example.com")
            denial = service.deny_action(pending["approval_id"], reason="not authorized")
            self.assertEqual(denial["status"], "denied")
            self.assertEqual(service.list_pending_approvals(), [])

    def test_approve_unknown_id_raises_clean_denial(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            approval = service.approve_action("does-not-exist", "anything")
            self.assertEqual(approval["status"], "denied")

    def test_approvals_mode_disabled_denies_without_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp), approval_mode="disabled")
            result = service.run_skill("test_high_risk", "example.com")
            self.assertEqual(result["status"], "denied")
            self.assertEqual(service.list_pending_approvals(), [])


class TestStateAndSummary(unittest.TestCase):
    def test_state_summary_reflects_executed_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            service.run_skill("test_low_risk", "example.com")
            summary = service.state_summary()
            self.assertEqual(summary["engagement"], "test-engagement")
            self.assertEqual(summary["targets"], ["example.com"])
            self.assertEqual(summary["finding_count"], 1)

    def test_list_findings_filters_by_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp), allowed_targets=["example.com", "10.0.0.5"])
            service.run_skill("test_low_risk", "example.com")
            service.run_skill("test_low_risk", "10.0.0.5")
            self.assertEqual(len(service.list_findings()), 2)
            self.assertEqual(len(service.list_findings(target="example.com")), 1)


class TestAttackPaths(unittest.TestCase):
    def test_attack_paths_runs_on_empty_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            service = _make_service(Path(tmp))
            result = service.attack_paths()
            self.assertEqual(result["node_count"], 0)
            self.assertEqual(result["edge_count"], 0)
            self.assertEqual(result["paths"], [])
            self.assertEqual(result["chokepoints"], [])


if __name__ == "__main__":
    unittest.main()