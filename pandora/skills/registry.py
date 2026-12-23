from __future__ import annotations

from typing import Type

from .base import Skill


class SkillRegistry:
    def __init__(self):
        self._skills: dict[str, Type[Skill]] = {}

    def register(self, skill_class: Type[Skill]) -> None:
        self._skills[skill_class.name] = skill_class

    def get(self, name: str) -> Type[Skill] | None:
        return self._skills.get(name)

    def list_skills(self) -> list[str]:
        return sorted(self._skills.keys())

    def create(self, name: str) -> Skill | None:
        cls = self._skills.get(name)
        if cls is None:
            return None
        return cls()

    def skills_by_risk(self, risk: str) -> list[str]:
        return sorted(
            name for name, cls in self._skills.items()
            if cls.risk.value == risk
        )
