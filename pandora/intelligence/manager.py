from __future__ import annotations

import logging

from .base import IntelligenceProvider
from .exceptions import IntelligenceError
from .schemas import IntelligenceRequest, IntelligenceResponse


class IntelligenceManager:
    def __init__(
        self,
        provider: IntelligenceProvider | None = None,
        *,
        enabled: bool = True,
        fallback: str = "continue_without_ai",
    ):
        self.provider = provider
        self.enabled = enabled
        self.fallback = fallback
        self.logger = logging.getLogger("pandora.intelligence")

    @property
    def available(self) -> bool:
        if not self.enabled or self.provider is None:
            return False

        try:
            return self.provider.healthcheck()
        except Exception:
            self.logger.exception("Provider healthcheck failed")
            return False

    def ask(
        self,
        request: IntelligenceRequest,
    ) -> IntelligenceResponse | None:
        if not self.enabled or self.provider is None:
            return self._unavailable("Intelligence is disabled")

        try:
            return self.provider.generate(request)
        except IntelligenceError:
            self.logger.exception("Inference failed")
            if self.fallback == "continue_without_ai":
                return None
            raise

    def _unavailable(self, reason: str) -> IntelligenceResponse | None:
        self.logger.info(reason)
        if self.fallback == "continue_without_ai":
            return None
        raise IntelligenceError(reason)