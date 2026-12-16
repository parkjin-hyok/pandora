from abc import ABC, abstractmethod

from .schemas import IntelligenceRequest, IntelligenceResponse


class IntelligenceProvider(ABC):
    name: str

    @abstractmethod
    def generate(
        self,
        request: IntelligenceRequest,
    ) -> IntelligenceResponse:
        raise NotImplementedError

    @abstractmethod
    def healthcheck(self) -> bool:
        raise NotImplementedError
