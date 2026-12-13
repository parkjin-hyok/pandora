from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class ToolResult:
    success: bool
    command: list[str]
    stdout: str
    stderr: str
    returncode: int
    parsed: dict[str, Any]


class Tool(ABC):
    name: str

    @abstractmethod
    def run(self, *args, **kwargs) -> ToolResult:
        raise NotImplementedError
