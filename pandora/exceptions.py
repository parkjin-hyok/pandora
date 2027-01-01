class PandoraError(Exception):
    """Base framework exception."""


class PolicyViolation(PandoraError):
    """Raised when an action violates configured policy."""


class ApprovalDenied(PandoraError):
    """Raised when operator approval is denied or unavailable."""


class AgentExecutionError(PandoraError):
    """Raised when an agent fails during execution."""


class ApprovalPending(PandoraError):
    """Raised by an MCP-driven approval gate when a high-risk action
    requires an out-of-band, human-operator confirmation before it can
    proceed.

    Unlike ApprovalDenied (a terminal rejection), this is a control-flow
    signal: the caller should surface `approval_id` and `challenge` to a
    human operator, who must call the gate's `approve`/`deny` entry point
    out of band. Re-issuing the identical action afterward will either
    proceed (if granted) or raise ApprovalDenied (if denied or mismatched).
    """

    def __init__(
        self,
        approval_id: str,
        action: str,
        target: str | None,
        *,
        agent: str | None = None,
        engagement: str | None = None,
        command: list[str] | None = None,
        challenge: str = "",
    ):
        self.approval_id = approval_id
        self.action = action
        self.target = target
        self.agent = agent
        self.engagement = engagement
        self.command = command
        self.challenge = challenge
        super().__init__(
            f"approval pending for action={action!r} target={target!r} "
            f"approval_id={approval_id} (requires operator confirmation)"
        )