from __future__ import annotations

import getpass
import json
import os
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ApprovalManager:
    """Interactive, fail-closed approval gate with append-only JSONL audit records."""

    def __init__(self, audit_path: str | Path):
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        self._write_lock = threading.Lock()

    def request(self, action: str, target: str | None = None) -> None:
        if not action or not action.strip():
            raise ValueError("Approval action must be a non-empty string")

        target_value = target or "(no target)"
        challenge = f"APPROVE {action} {target_value}"

        if not sys.stdin.isatty():
            self._record(action, target, False, "denied_non_interactive")
            raise PermissionError(
                f"Action '{action}' requires operator approval, but stdin is not interactive"
            )

        print("\nPANDORA OPERATOR APPROVAL REQUIRED")
        print(f"Action: {action}")
        print(f"Target: {target_value}")
        print("This approval applies only to this action and target.")
        print(f"Type exactly: {challenge}")

        try:
            response = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            self._record(action, target, False, "denied_no_operator_response")
            raise PermissionError(f"Operator approval denied for action '{action}'") from None

        approved = response == challenge
        self._record(
            action,
            target,
            approved,
            "approved_by_operator" if approved else "denied_or_mismatched_confirmation",
        )
        if not approved:
            raise PermissionError(f"Operator approval denied for action '{action}'")

    def _record(self, action: str, target: str | None, approved: bool, reason: str) -> None:
        event: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": "operator_approval",
            "action": action,
            "target": target,
            "approved": approved,
            "reason": reason,
            "operator": getpass.getuser(),
            "pid": os.getpid(),
        }
        encoded = json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n"
        with self._write_lock:
            with self.audit_path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
