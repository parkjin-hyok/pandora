from abc import ABC, abstractmethod

from ..state import PandoraState


class StateBackend(ABC):
    @abstractmethod
    def save(self, state: PandoraState) -> None:
        raise NotImplementedError

    @abstractmethod
    def load(self) -> PandoraState:
        raise NotImplementedError
