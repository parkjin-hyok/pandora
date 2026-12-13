from .agents.base import Agent
from .agents.recon import ReconAgent
from .agents.reporting import ReportingAgent
from .agents.web import WebAgent
from .config import PandoraConfig
from .logging_setup import setup_logging
from .policy import PolicyEngine
from .state import PandoraState


class Orchestrator:
    def __init__(self, config: PandoraConfig):
        self.config = config
        self.logger = setup_logging(config.runtime.log_dir, config.runtime.verbose)
        self.policy = PolicyEngine(config.scope)
        self.state = PandoraState(engagement=config.engagement)
        self.agents: list[Agent] = [
            ReconAgent(config, self.policy, self.state),
            WebAgent(config, self.policy, self.state),
            ReportingAgent(config, self.policy, self.state),
        ]

    def run(self) -> None:
        self.logger.info("[orchestrator] starting engagement=%s", self.config.engagement)

        for agent in self.agents:
            decision = self.policy.is_agent_allowed(agent.name)
            if not decision.allowed:
                self.logger.warning("[orchestrator] skipping agent=%s reason=%s", agent.name, decision.reason)
                continue

            self.logger.info("[orchestrator] running agent=%s", agent.name)
            try:
                agent.run()
            except Exception as exc:
                self.logger.error("[orchestrator] agent=%s failed: %s", agent.name, exc)

        state_path = f"{self.config.runtime.workspace}/state.json"
        self.state.save(state_path)
        self.logger.info("[orchestrator] state saved to %s", state_path)
        self.logger.info("[orchestrator] engagement complete")
