from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SkillRisk(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SkillResult:
    success: bool
    skill_name: str
    target: str
    data: dict[str, Any] = field(default_factory=dict)
    findings: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    raw_output: str = ""


@dataclass
class SkillContext:
    engagement: str
    agent: str
    workspace: Any
    policy: Any
    state: Any
    config: Any


class Skill(ABC):
    name: str
    description: str
    risk: SkillRisk = SkillRisk.MEDIUM
    requires_approval: bool = True

    @abstractmethod
    def execute(self, target: str, context: SkillContext, **kwargs) -> SkillResult:
        raise NotImplementedError

    def enforce(self, context: SkillContext, action: str, target: str) -> None:
        context.policy.require_approval(
            action,
            target,
            agent=self.name,
            engagement=context.engagement,
            skill_requires_approval=self.requires_approval,
        )