import json
import sqlite3
from pathlib import Path

from ..state import Finding, PandoraState
from .base import StateBackend


class SQLiteStateBackend(StateBackend):
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    engagement TEXT NOT NULL,
                    targets TEXT NOT NULL,
                    findings TEXT NOT NULL,
                    notes TEXT NOT NULL
                )
            """)
            conn.commit()

    def save(self, state: PandoraState) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO state (id, engagement, targets, findings, notes)
                VALUES (1, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    engagement=excluded.engagement,
                    targets=excluded.targets,
                    findings=excluded.findings,
                    notes=excluded.notes
            """, (
                state.engagement,
                json.dumps(state.targets),
                json.dumps([f.__dict__ for f in state.findings]),
                json.dumps(state.notes),
            ))
            conn.commit()

    def load(self) -> PandoraState:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT engagement, targets, findings, notes FROM state WHERE id = 1").fetchone()

        if not row:
            return PandoraState(engagement="unnamed-engagement")

        engagement, targets, findings, notes = row
        return PandoraState(
            engagement=engagement,
            targets=json.loads(targets),
            findings=[Finding(**item) for item in json.loads(findings)],
            notes=json.loads(notes),
        )
