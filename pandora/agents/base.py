from abc import ABC, abstractmethod

from ..config import PandoraConfig
from ..core.workspace import WorkspaceManager
from ..exceptions import ApprovalDenied, PolicyViolation
from ..logging_setup import setup_logging
from ..policy import PolicyEngine
from ..state import PandoraState


class Agent(ABC):
    name: str

    def __init__(
        self,
        config: PandoraConfig,
        policy: PolicyEngine,
        state: PandoraState,
        workspace: WorkspaceManager,
    ):
        self.config = config
        self.policy = policy
        self.state = state
        self.workspace = workspace
        self.logger = setup_logging(config.runtime.log_dir, config.runtime.verbose)
        self.audit = self.logger.getChild("audit")

    def enforce_policy(
        self,
        action_name: str,
        target: str | None = None,
        *,
        command: list[str] | None = None,
    ) -> None:
        agent_decision = self.policy.is_agent_allowed(self.name)
        if not agent_decision.allowed:
            raise PolicyViolation(agent_decision.reason)

        action_decision = self.policy.is_action_allowed(action_name)
        if not action_decision.allowed:
            raise PolicyViolation(action_decision.reason)

        if target:
            target_decision = self.policy.is_target_allowed(target)
            if not target_decision.allowed:
                raise PolicyViolation(target_decision.reason)

        try:
            self.policy.require_approval(
                action_name,
                target,
                agent=self.name,
                engagement=self.config.engagement,
                command=command,
            )
        except ApprovalDenied:
            raise
        except PermissionError as exc:
            raise ApprovalDenied(str(exc)) from exc

        self.audit.info(
            "policy_check_passed agent=%s action=%s target=%s",
            self.name,
            action_name,
            target,
        )

    @abstractmethod
    def run(self) -> None:
        raise NotImplementedError
