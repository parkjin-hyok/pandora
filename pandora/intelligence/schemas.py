from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class IntelligenceRequest:
    task: str
    objective: str
    context: dict[str, Any] = field(default_factory=dict)
    agent: str | None = None
    system_prompt: str | None = None
    temperature: float = 0.2
    max_tokens: int = 2048


@dataclass(slots=True)
class IntelligenceResponse:
    content: str
    provider: str
    model: str
    structured: dict[str, Any] | None = None
    duration_seconds: float = 0.0
