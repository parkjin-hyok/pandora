class IntelligenceError(Exception):
    """Base exception for Pandora intelligence services."""


class ProviderUnavailable(IntelligenceError):
    """Raised when the configured inference provider is unavailable."""


class InferenceTimeout(IntelligenceError):
    """Raised when inference exceeds its configured timeout."""


class InvalidModelResponse(IntelligenceError):
    """Raised when model output cannot be validated."""
