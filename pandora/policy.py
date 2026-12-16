from dataclasses import dataclass
from ipaddress import ip_address, ip_network
from urllib.parse import urlparse

from .config import ScopeConfig
from .exceptions import ApprovalDenied, PolicyViolation


@dataclass
class PolicyDecision:
    allowed: bool
    reason: str


class PolicyEngine:
    def __init__(self, scope: ScopeConfig, approval_manager=None, approval_config=None):
        self.scope = scope
        self.approval_manager = approval_manager
        self.approval_config = approval_config

    def set_approval_manager(self, approval_manager) -> None:
        self.approval_manager = approval_manager

    def is_agent_allowed(self, agent_name: str) -> PolicyDecision:
        if not self.scope.allowed_agents:
            return PolicyDecision(True, "No agent allowlist defined")
        if agent_name in self.scope.allowed_agents:
            return PolicyDecision(True, "Agent explicitly allowed")
        return PolicyDecision(False, f"Agent '{agent_name}' is not in allowed_agents")

    def is_action_allowed(self, action_name: str) -> PolicyDecision:
        if action_name in self.scope.forbidden_actions:
            return PolicyDecision(False, f"Action '{action_name}' is forbidden by policy")
        return PolicyDecision(True, "Action not forbidden")

    def require_approval(
        self,
        action_name: str,
        target: str | None = None,
        *,
        agent: str | None = None,
        engagement: str | None = None,
        command: list[str] | None = None,
    ) -> None:
        if action_name not in self.scope.high_risk_actions:
            return

        if self.approval_config and self.approval_config.mode == "disabled":
            raise ApprovalDenied(f"Action '{action_name}' is high-risk but approvals are disabled")

        if self.approval_manager is None:
            raise ApprovalDenied(
                f"Action '{action_name}' is high-risk but no approval manager is configured"
            )

        try:
            self.approval_manager.request(
                action_name,
                target,
                agent=agent,
                engagement=engagement,
                command=command,
            )
        except PermissionError as exc:
            raise ApprovalDenied(str(exc)) from exc

    def is_target_allowed(self, target: str) -> PolicyDecision:
        normalized = self._normalize_target(target)

        for blocked in self.scope.blocked_targets:
            if self._matches(normalized, blocked):
                return PolicyDecision(False, f"Target '{target}' matches blocked scope entry '{blocked}'")

        if not self.scope.allowed_targets:
            return PolicyDecision(False, "No allowed targets defined")

        for allowed in self.scope.allowed_targets:
            if self._matches(normalized, allowed):
                return PolicyDecision(True, f"Target '{target}' matches allowed scope entry '{allowed}'")

        return PolicyDecision(False, f"Target '{target}' is outside allowed scope")

    def _normalize_target(self, target: str) -> str:
        target = target.strip()
        if "://" in target:
            parsed = urlparse(target)
            return parsed.hostname or target
        return target

    def _matches(self, target: str, scope_entry: str) -> bool:
        entry = scope_entry.strip()
        if entry == "*":
            return True
        if target == entry:
            return True
        if entry.startswith("*."):
            suffix = entry[1:]
            return target.endswith(suffix)
        try:
            if "/" in entry:
                network = ip_network(entry, strict=False)
                addr = ip_address(target)
                return addr in network
        except ValueError:
            pass
        return False
