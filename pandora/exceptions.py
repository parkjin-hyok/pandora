class PandoraError(Exception):
    """Base framework exception."""


class PolicyViolation(PandoraError):
    """Raised when an action violates configured policy."""


class ApprovalDenied(PandoraError):
    """Raised when operator approval is denied or unavailable."""


class AgentExecutionError(PandoraError):
    """Raised when an agent fails during execution."""
