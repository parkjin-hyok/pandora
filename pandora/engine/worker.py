from __future__ import annotations

import logging
import threading
import time
from typing import Any

from ..skills.base import SkillContext
from ..skills.registry import SkillRegistry
from .budget import BudgetLedger, BudgetExceeded
from .intents import Intent, IntentState, IntentStore


class Worker:
    """Claims and executes intents from the store.

    Workers run in a loop, claiming intents, executing the referenced
    skills, and settling intents to terminal states.
    """

    def __init__(
        self,
        name: str,
        intent_store: IntentStore,
        skill_registry: SkillRegistry,
        budget: BudgetLedger | None = None,
        logger: logging.Logger | None = None,
    ):
        self.name = name
        self.intents = intent_store
        self.skills = skill_registry
        self.budget = budget or BudgetLedger()
        self.logger = logger or logging.getLogger(f"pandora.worker.{name}")
        self._running = False
        self._thread: threading.Thread | None = None
        self._stats = {
            "claimed": 0,
            "done": 0,      # must match IntentState.DONE.value - _loop() indexes
            "blocked": 0,   # this dict with result_state.value for every terminal
            "exhausted": 0, # state _execute() can return (done/blocked/exhausted)
            "errors": 0,
        }

    def start(self, context_factory, poll_interval: float = 1.0) -> None:
        """Start the worker loop in a background thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._loop,
            args=(context_factory, poll_interval),
            daemon=True,
            name=f"pandora-worker-{self.name}",
        )
        self._thread.start()
        self.logger.info("worker %s started", self.name)

    def stop(self) -> None:
        """Stop the worker loop."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)
        self.logger.info("worker %s stopped", self.name)

    def _loop(self, context_factory, poll_interval: float) -> None:
        while self._running:
            intent = self.intents.claim_next(self.name)
            if intent is None:
                time.sleep(poll_interval)
                continue

            self._stats["claimed"] += 1
            self.logger.info(
                "[worker %s] claimed intent #%s: %s",
                self.name, intent.id, intent.title,
            )

            try:
                result_state, result_data, error = self._execute(
                    intent, context_factory
                )
                self.intents.settle(
                    intent.id, result_state,
                    result=result_data, error=error,
                    attempt_count=intent.attempt_count,
                )
                self._stats[result_state.value] += 1
                self.logger.info(
                    "[worker %s] intent #%s → %s",
                    self.name, intent.id, result_state.value,
                )
            except Exception as exc:
                self.intents.settle(
                    intent.id, IntentState.BLOCKED,
                    error=str(exc),
                )
                self._stats["errors"] += 1
                self.logger.error(
                    "[worker %s] intent #%s error: %s",
                    self.name, intent.id, exc,
                )

    def _execute(
        self,
        intent: Intent,
        context_factory,
    ) -> tuple[IntentState, dict, str]:
        """Execute a single intent. Returns (state, result, error)."""

        # Check budget
        if not self.budget.check_intent(intent.id):
            return (
                IntentState.EXHAUSTED,
                {},
                "Budget exceeded",
            )

        skill_name = intent.metadata.get("skill")
        target = intent.metadata.get("target")

        if not skill_name or not target:
            return (
                IntentState.BLOCKED,
                {},
                f"Intent missing skill or target: skill={skill_name}, target={target}",
            )

        # Get skill
        skill = self.skills.create(skill_name)
        if skill is None:
            return (
                IntentState.BLOCKED,
                {},
                f"Skill '{skill_name}' not found in registry",
            )

        # Build context
        context = context_factory(self.name)

        # Execute skill
        try:
            result = skill.execute(target, context, **intent.metadata.get("params", {}))
        except Exception as exc:
            intent.attempt_count += 1
            if intent.attempt_count >= intent.max_attempts:
                return (IntentState.BLOCKED, {}, str(exc))
            return (IntentState.EXHAUSTED, {}, str(exc))

        # Consume budget
        tokens_used = len(str(result.data)) // 4  # rough estimate
        self.budget.consume_intent(intent.id, tokens_used)

        if result.success:
            return (IntentState.DONE, result.data, "")
        else:
            return (
                IntentState.EXHAUSTED,
                result.data,
                "; ".join(result.errors) if result.errors else "Skill failed",
            )

    def stats(self) -> dict:
        return dict(self._stats)