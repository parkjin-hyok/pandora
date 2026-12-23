from abc import ABC, abstractmethod

from ..config import PandoraConfig
from ..core.workspace import WorkspaceManager
from ..exceptions import ApprovalDenied, PolicyViolation
from ..logging_setup import setup_logging
from ..policy import PolicyEngine
from ..skills.base import SkillContext
from ..skills.registry import SkillRegistry
from ..state import PandoraState


class Agent(ABC):
    name: str

    def __init__(
        self,
        config: PandoraConfig,
        policy: PolicyEngine,
        state: PandoraState,
        workspace: WorkspaceManager,
        skill_registry: SkillRegistry | None = None,
    ):
        self.config = config
        self.policy = policy
        self.state = state
        self.workspace = workspace
        self.skill_registry = skill_registry or SkillRegistry()
        self.logger = setup_logging(config.runtime.log_dir, config.runtime.verbose)
        self.audit = self.logger.getChild("audit")

    def build_skill_context(self) -> SkillContext:
        return SkillContext(
            engagement=self.config.engagement,
            agent=self.name,
            workspace=self.workspace,
            policy=self.policy,
            state=self.state,
            config=self.config,
        )

    def run_skill(
        self,
        skill_name: str,
        target: str,
        **kwargs,
    ):
        skill = self.skill_registry.create(skill_name)
        if skill is None:
            raise ValueError(f"Skill '{skill_name}' not found in registry")

        context = self.build_skill_context()
        result = skill.execute(target, context, **kwargs)

        # Record findings from skill into state
        for finding_data in result.findings:
            from ..state import Finding
            self.state.add_finding(Finding(
                title=f"[{self.name}:{skill_name}] {finding_data.get('type', 'finding')}",
                severity=finding_data.get("severity", "info"),
                target=target,
                description=finding_data.get("type", "Skill finding"),
                evidence=finding_data,
                remediation=finding_data.get("remediation", "Review and validate."),
            ))

        return result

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
