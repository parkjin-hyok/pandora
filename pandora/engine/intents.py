from __future__ import annotations

import json
import sqlite3
import threading
import time
import uuid
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path
from typing import Any


class IntentState(str, Enum):
    OPEN = "open"
    RUNNING = "running"
    DONE = "done"
    BLOCKED = "blocked"
    EXHAUSTED = "exhausted"
    STOPPED = "stopped"
    PAUSED = "paused"


@dataclass
class Intent:
    id: str
    task_id: str
    goal_id: str
    title: str
    description: str
    state: IntentState = IntentState.OPEN
    owner: str = ""  # worker name or ""
    priority: int = 0
    attempt_count: int = 0
    max_attempts: int = 3
    budget_tokens: int = 0  # 0 = unlimited
    tokens_used: int = 0
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    claimed_at: float | None = None
    completed_at: float | None = None
    result: dict[str, Any] = field(default_factory=dict)
    error: str = ""
    parent_intent_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["state"] = self.state.value
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "Intent":
        data = dict(data)
        data["state"] = IntentState(data.get("state", "open"))
        return cls(**data)


class IntentStore:
    """SQLite-backed intent store with claim semantics."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._local = threading.local()
        self._init_db()

    def _conn(self) -> sqlite3.Connection:
        if not hasattr(self._local, "conn") or self._local.conn is None:
            self._local.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self._local.conn.row_factory = sqlite3.Row
            self._local.conn.execute("PRAGMA journal_mode=WAL")
        return self._local.conn

    def _init_db(self) -> None:
        conn = sqlite3.connect(str(self.db_path))
        conn.execute("""
            CREATE TABLE IF NOT EXISTS intents (
                id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                goal_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                state TEXT NOT NULL DEFAULT 'open',
                owner TEXT DEFAULT '',
                priority INTEGER DEFAULT 0,
                attempt_count INTEGER DEFAULT 0,
                max_attempts INTEGER DEFAULT 3,
                budget_tokens INTEGER DEFAULT 0,
                tokens_used INTEGER DEFAULT 0,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                claimed_at REAL,
                completed_at REAL,
                result TEXT DEFAULT '{}',
                error TEXT DEFAULT '',
                parent_intent_id TEXT,
                metadata TEXT DEFAULT '{}'
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_intents_task ON intents(task_id, state)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_intents_claim ON intents(state, priority DESC, created_at)
        """)
        conn.commit()
        conn.close()

    def create(self, intent: Intent) -> Intent:
        """Insert a new intent.

        Raises sqlite3.IntegrityError if intent.id already exists (ids are
        derived deterministically by the planner, so a caller that cannot
        guarantee uniqueness - e.g. across a hash-truncation collision -
        should catch this rather than let it propagate as an unhandled
        crash of the calling agent).
        """
        conn = self._conn()
        conn.execute("""
            INSERT INTO intents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            intent.id, intent.task_id, intent.goal_id,
            intent.title, intent.description,
            intent.state.value, intent.owner,
            intent.priority, intent.attempt_count, intent.max_attempts,
            intent.budget_tokens, intent.tokens_used,
            intent.created_at, intent.updated_at,
            intent.claimed_at, intent.completed_at,
            json.dumps(intent.result), intent.error,
            intent.parent_intent_id,
            json.dumps(intent.metadata),
        ))
        conn.commit()
        return intent

    def get(self, intent_id: str) -> Intent | None:
        conn = self._conn()
        row = conn.execute(
            "SELECT * FROM intents WHERE id = ?", (intent_id,)
        ).fetchone()
        if not row:
            return None
        return self._row_to_intent(row)

    def update(self, intent: Intent) -> None:
        intent.updated_at = time.time()
        conn = self._conn()
        conn.execute("""
            UPDATE intents SET
                state=?, owner=?, priority=?,
                attempt_count=?, max_attempts=?,
                budget_tokens=?, tokens_used=?,
                updated_at=?, claimed_at=?, completed_at=?,
                result=?, error=?, metadata=?
            WHERE id=?
        """, (
            intent.state.value, intent.owner, intent.priority,
            intent.attempt_count, intent.max_attempts,
            intent.budget_tokens, intent.tokens_used,
            intent.updated_at, intent.claimed_at, intent.completed_at,
            json.dumps(intent.result), intent.error,
            json.dumps(intent.metadata),
            intent.id,
        ))
        conn.commit()

    def claim_next(self, worker_name: str, task_id: str | None = None) -> Intent | None:
        """Atomically claim the highest-priority open intent."""
        conn = self._conn()
        with conn:  # transaction
            query = """
                SELECT * FROM intents
                WHERE state = 'open'
            """
            params: list = []
            if task_id:
                query += " AND task_id = ?"
                params.append(task_id)
            query += " ORDER BY priority DESC, created_at ASC LIMIT 1"

            row = conn.execute(query, params).fetchone()
            if not row:
                return None

            # CAS claim
            cursor = conn.execute("""
                UPDATE intents SET state='running', owner=?, claimed_at=?, updated_at=?
                WHERE id=? AND state='open'
            """, (worker_name, time.time(), time.time(), row["id"]))
            if cursor.rowcount == 0:
                return None  # lost the race

            updated_row = conn.execute(
                "SELECT * FROM intents WHERE id = ?", (row["id"],)
            ).fetchone()
            return self._row_to_intent(updated_row)

    def settle(
        self,
        intent_id: str,
        state: IntentState,
        result: dict | None = None,
        error: str = "",
        attempt_count: int | None = None,
    ) -> bool:
        """Settle an intent to a terminal state.

        attempt_count, when given, is persisted alongside the terminal
        state - callers (e.g. Worker) increment it in-memory on failure
        and must pass it here, or the count resets to whatever was last
        written every time the intent is reloaded from the store.
        """
        conn = self._conn()
        with conn:
            if attempt_count is not None:
                cursor = conn.execute("""
                    UPDATE intents SET state=?, result=?, error=?, completed_at=?, updated_at=?, attempt_count=?
                    WHERE id=? AND state='running'
                """, (
                    state.value,
                    json.dumps(result or {}),
                    error,
                    time.time(), time.time(),
                    attempt_count,
                    intent_id,
                ))
            else:
                cursor = conn.execute("""
                    UPDATE intents SET state=?, result=?, error=?, completed_at=?, updated_at=?
                    WHERE id=? AND state='running'
                """, (
                    state.value,
                    json.dumps(result or {}),
                    error,
                    time.time(), time.time(),
                    intent_id,
                ))
            return cursor.rowcount > 0

    def frontier(self, task_id: str | None = None, limit: int = 50) -> list[Intent]:
        """Get open intents ordered by priority."""
        conn = self._conn()
        query = "SELECT * FROM intents WHERE state = 'open'"
        params: list = []
        if task_id:
            query += " AND task_id = ?"
            params.append(task_id)
        query += " ORDER BY priority DESC, created_at ASC LIMIT ?"
        params.append(limit)

        rows = conn.execute(query, params).fetchall()
        return [self._row_to_intent(r) for r in rows]

    def count_for_task(self, task_id: str) -> int:
        """Total number of intents ever created for a task, any state."""
        conn = self._conn()
        row = conn.execute(
            "SELECT COUNT(*) AS n FROM intents WHERE task_id = ?", (task_id,)
        ).fetchone()
        return row["n"] if row else 0

    def running_for_task(self, task_id: str) -> list[Intent]:
        conn = self._conn()
        rows = conn.execute(
            "SELECT * FROM intents WHERE task_id = ? AND state = 'running'",
            (task_id,),
        ).fetchall()
        return [self._row_to_intent(r) for r in rows]

    def reset_expired_claims(self, ttl_seconds: int = 300) -> int:
        """Reset running intents whose claim has expired (crashed worker)."""
        conn = self._conn()
        cutoff = time.time() - ttl_seconds
        with conn:
            cursor = conn.execute("""
                UPDATE intents SET state='open', owner='', claimed_at=NULL, updated_at=?
                WHERE state='running' AND claimed_at < ?
            """, (time.time(), cutoff))
            return cursor.rowcount

    def _row_to_intent(self, row: sqlite3.Row) -> Intent:
        return Intent(
            id=row["id"],
            task_id=row["task_id"],
            goal_id=row["goal_id"],
            title=row["title"],
            description=row["description"],
            state=IntentState(row["state"]),
            owner=row["owner"],
            priority=row["priority"],
            attempt_count=row["attempt_count"],
            max_attempts=row["max_attempts"],
            budget_tokens=row["budget_tokens"],
            tokens_used=row["tokens_used"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            claimed_at=row["claimed_at"],
            completed_at=row["completed_at"],
            result=json.loads(row["result"] or "{}"),
            error=row["error"],
            parent_intent_id=row["parent_intent_id"],
            metadata=json.loads(row["metadata"] or "{}"),
        )