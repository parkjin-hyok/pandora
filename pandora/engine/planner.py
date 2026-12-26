from __future__ import annotations

import logging
import sqlite3
import time
from typing import Any

from .budget import BudgetLedger
from .goals import Goal, GoalStore
from .intents import Intent, IntentState, IntentStore


class Planner:
    """Generates intents from goals based on current state.

    The planner runs periodically, evaluates open goals against the
    current engagement state, and emits new intents or marks goals as met.
    """

    def __init__(
        self,
        intent_store: IntentStore,
        goal_store: GoalStore,
        budget: BudgetLedger | None = None,
        logger: logging.Logger | None = None,
    ):
        self.intents = intent_store
        self.goals = goal_store
        self.budget = budget or BudgetLedger()
        self.logger = logger or logging.getLogger("pandora.planner")
        self._round = 0

    def plan(self, task_id: str, state: Any) -> list[Intent]:
        """Run one planning round. Returns newly created intents."""
        self._round += 1
        self.logger.info(
            "[planner] round %d for task %s", self._round, task_id
        )

        open_goals = self.goals.open_goals(task_id)
        if not open_goals:
            self.logger.info("[planner] no open goals for task %s", task_id)
            return []

        new_intents = []
        for goal in open_goals:
            # Check if goal is already met by existing state
            if self._goal_met(goal, state):
                goal.state = "met"
                self.goals.update(goal)
                self.logger.info(
                    "[planner] goal met: %s", goal.text
                )
                continue

            # Generate intents for unmet goal
            intents = self._intents_for_goal(goal, state)
            for intent in intents:
                # Check for duplicates
                existing = self._find_similar(intent)
                if existing:
                    self.logger.debug(
                        "[planner] skipping duplicate intent: %s", intent.title
                    )
                    continue

                # Check budget
                if not self.budget.check_intent(intent.id):
                    self.logger.warning(
                        "[planner] budget exhausted, skipping: %s", intent.title
                    )
                    continue

                try:
                    self.intents.create(intent)
                except sqlite3.IntegrityError:
                    # Same id already exists (e.g. a hash-truncation
                    # collision on top of the frontier/running check
                    # above) - treat it as a duplicate instead of
                    # crashing the planning round.
                    self.logger.debug(
                        "[planner] intent id collision, skipping: %s", intent.id
                    )
                    continue
                new_intents.append(intent)
                self.logger.info(
                    "[planner] created intent: %s (priority=%d)",
                    intent.title, intent.priority,
                )

        return new_intents

    def _goal_met(self, goal: Goal, state: Any) -> bool:
        """Check if a goal has been satisfied by current state."""
        # Simple heuristic: check if findings contain relevant evidence
        if not hasattr(state, "findings"):
            return False

        goal_keywords = goal.text.lower().split()
        for finding in state.findings:
            finding_text = (
                f"{finding.title} {finding.description}"
            ).lower()
            # If any significant keyword from the goal appears in findings
            matches = sum(
                1 for kw in goal_keywords
                if len(kw) > 3 and kw in finding_text
            )
            if matches >= 2:
                return True

        return False

    def _intents_for_goal(self, goal: Goal, state: Any) -> list[Intent]:
        """Generate concrete intents for a goal."""
        intents = []
        vuln_class = goal.vuln_class.lower()

        # Map vuln classes to skill invocations
        skill_map = {
            "recon": ["port_scan", "dns_enum", "service_enum"],
            "web": ["http_probe", "dir_bruteforce", "ssl_analyze"],
            "network": ["port_scan", "service_enum"],
            "ad": ["ad_enum", "kerberoast", "bloodhound_collect"],
            "cloud": ["iam_enum", "s3_audit"],
            "smb": ["smb_enum"],
            "ldap": ["ldap_enum"],
        }

        skills = skill_map.get(vuln_class, ["port_scan"])
        targets = getattr(state, "targets", [])

        for skill_name in skills:
            for target in targets[:5]:  # Limit to first 5 targets
                intent = Intent(
                    id=f"{goal.id}-{skill_name}-{hash(target) % 10000}",
                    task_id=goal.task_id,
                    goal_id=goal.id,
                    title=f"Run {skill_name} on {target}",
                    description=f"Execute skill '{skill_name}' against target '{target}' to satisfy goal: {goal.text}",
                    priority=goal.priority,
                    metadata={
                        "skill": skill_name,
                        "target": target,
                        "vuln_class": vuln_class,
                    },
                )
                intents.append(intent)

        return intents

    def _find_similar(self, intent: Intent) -> Intent | None:
        """Check if a similar intent already exists.

        Must check more than just the open frontier: once a worker claims
        an intent its state flips to "running" and it drops out of
        frontier(), so a goal that is still open when the next planning
        round runs (common - _goal_met() only flips once a matching
        finding shows up) would otherwise regenerate the same
        deterministic intent id and crash create() with a sqlite
        UNIQUE-constraint IntegrityError.
        """
        candidates = (
            self.intents.frontier(intent.task_id, limit=200)
            + self.intents.running_for_task(intent.task_id)
        )
        for existing in candidates:
            if (
                existing.title == intent.title
                and existing.metadata.get("skill") == intent.metadata.get("skill")
                and existing.metadata.get("target") == intent.metadata.get("target")
            ):
                return existing
        return None