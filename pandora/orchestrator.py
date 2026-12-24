from pathlib import Path

from .agents.ad import ActiveDirectoryAgent
from .agents.base import Agent
from .agents.cloud import CloudAgent
from .agents.downloader import DownloaderAgent
from .agents.graph import GraphAgent
from .agents.recon import ReconAgent
from .agents.reporting import ReportingAgent
from .agents.web import WebAgent
from .config import PandoraConfig
from .core.approvals import ApprovalManager
from .core.plugins import PluginLoader
from .core.queue import Task, TaskQueue
from .core.workspace import WorkspaceManager
from .exceptions import ApprovalDenied, PolicyViolation
from .logging_setup import setup_logging
from .policy import PolicyEngine
from .skills.ad import AdEnumSkill, BloodhoundCollectSkill, KerberoastSkill
from .skills.cloud import IamEnumSkill, S3AuditSkill
from .skills.network import LdapEnumSkill, SmbEnumSkill
from .skills.recon import DnsEnumSkill, PortScanSkill, ServiceEnumSkill
from .skills.registry import SkillRegistry
from .skills.web import DirBruteforceSkill, HttpProbeSkill, SslAnalyzeSkill
from .state import PandoraState
from .storage.sqlite import SQLiteStateBackend


class Orchestrator:
    def __init__(self, config: PandoraConfig):
        self.config = config
        self.logger = setup_logging(config.runtime.log_dir, config.runtime.verbose)
        self.workspace = WorkspaceManager(config.runtime.workspace)
        approval_path = Path(config.runtime.log_dir) / "approvals.jsonl"
        self.approvals = ApprovalManager(approval_path)
        self.policy = PolicyEngine(
            config.scope,
            approval_manager=self.approvals,
            approval_config=config.approvals,
        )
        self.state = PandoraState(engagement=config.engagement)
        self.queue = TaskQueue()
        self.plugins = PluginLoader()
        self.skill_registry = SkillRegistry()
        self._register_default_skills()

        self.agents: list[Agent] = [
            ReconAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
            WebAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
            DownloaderAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
            ActiveDirectoryAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
            CloudAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
            GraphAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
            ReportingAgent(config, self.policy, self.state, self.workspace, self.skill_registry),
        ]

    def _register_default_skills(self) -> None:
        for skill_class in [
            PortScanSkill,
            ServiceEnumSkill,
            DnsEnumSkill,
            HttpProbeSkill,
            DirBruteforceSkill,
            SslAnalyzeSkill,
            AdEnumSkill,
            KerberoastSkill,
            BloodhoundCollectSkill,
            SmbEnumSkill,
            LdapEnumSkill,
            IamEnumSkill,
            S3AuditSkill,
        ]:
            self.skill_registry.register(skill_class)

    def run(self) -> None:
        self.logger.info("[orchestrator] starting engagement=%s", self.config.engagement)
        self.logger.info("[orchestrator] registered skills=%s", self.skill_registry.list_skills())

        for plugin in self.config.plugins:
            try:
                loaded = self.plugins.load(plugin["module"], plugin["class"])
                self.logger.info("[orchestrator] loaded plugin=%s", loaded.__class__.__name__)
            except Exception as exc:
                self.logger.error("[orchestrator] plugin load failed: %s", exc)

        for agent in self.agents:
            decision = self.policy.is_agent_allowed(agent.name)
            if not decision.allowed:
                self.logger.warning("[orchestrator] skipping agent=%s reason=%s", agent.name, decision.reason)
                continue
            self.queue.enqueue(Task(name=f"run_{agent.name}", payload={"agent": agent.name}))

        while not self.queue.is_empty():
            task = self.queue.dequeue()
            if task is None:
                break

            agent_name = task.payload.get("agent")
            agent = self._get_agent(agent_name)
            if agent is None:
                self.logger.warning("[orchestrator] no agent found for %s", agent_name)
                continue

            self.logger.info("[orchestrator] running agent=%s", agent.name)
            try:
                agent.run()
            except PolicyViolation as exc:
                self.logger.warning("[orchestrator] agent=%s policy blocked: %s", agent.name, exc)
                self.state.add_note(f"Policy blocked {agent.name}: {exc}")
            except ApprovalDenied as exc:
                self.logger.warning("[orchestrator] agent=%s approval denied: %s", agent.name, exc)
                self.state.add_note(f"Approval denied for {agent.name}: {exc}")
            except Exception as exc:
                self.logger.exception("[orchestrator] agent=%s failed: %s", agent.name, exc)
                self.state.add_note(f"Agent {agent.name} failed: {exc}")

        self._save_state()
        self.logger.info("[orchestrator] engagement complete")

    def _get_agent(self, name: str) -> Agent | None:
        for agent in self.agents:
            if agent.name == name:
                return agent
        return None

    def _save_state(self) -> None:
        if self.config.runtime.state_backend == "sqlite":
            backend = SQLiteStateBackend(self.config.runtime.sqlite_path)
            backend.save(self.state)
            self.logger.info("[orchestrator] state saved to sqlite backend")
        else:
            import json
            state_path = self.workspace.save_text(
                "state/state.json",
                json.dumps(self.state.to_dict(), indent=2),
            )
            self.logger.info("[orchestrator] state saved to %s", state_path)