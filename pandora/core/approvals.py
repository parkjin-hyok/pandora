from __future__ import annotations

import getpass
import json
import os
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..exceptions import ApprovalDenied


class ApprovalManager:
    """Interactive, fail-closed approval gate with append-only JSONL audit records."""

    def __init__(self, audit_path: str | Path):
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        self._write_lock = threading.Lock()

    def request(
        self,
        action: str,
        target: str | None = None,
        *,
        agent: str | None = None,
        engagement: str | None = None,
        command: list[str] | None = None,
    ) -> None:
        if not action or not action.strip():
            raise ValueError("Approval action must be a non-empty string")

        action = action.strip()
        target_value = target or "(no target)"
        challenge = f"APPROVE {action} {target_value}"
        approval_id = str(uuid.uuid4())

        if not sys.stdin.isatty():
            self._record(
                approval_id=approval_id,
                action=action,
                target=target,
                agent=agent,
                engagement=engagement,
                command=command,
                approved=False,
                reason="denied_non_interactive",
                challenge=challenge,
            )
            raise ApprovalDenied(
                f"Action '{action}' requires operator approval, but stdin is not interactive"
            )

        print("\nPANDORA OPERATOR APPROVAL REQUIRED")
        print(f"Engagement: {engagement or '(unknown)'}")
        print(f"Agent: {agent or '(unknown)'}")
        print(f"Action: {action}")
        print(f"Target: {target_value}")
        if command:
            print(f"Command: {' '.join(command)}")
        print("This approval applies only to this action and target.")
        print(f"Type exactly: {challenge}")

        try:
            response = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            self._record(
                approval_id=approval_id,
                action=action,
                target=target,
                agent=agent,
                engagement=engagement,
                command=command,
                approved=False,
                reason="denied_no_operator_response",
                challenge=challenge,
            )
            raise ApprovalDenied(f"Operator approval denied for action '{action}'") from None

        approved = response == challenge
        self._record(
            approval_id=approval_id,
            action=action,
            target=target,
            agent=agent,
            engagement=engagement,
            command=command,
            approved=approved,
            reason="approved_by_operator" if approved else "denied_or_mismatched_confirmation",
            challenge=challenge,
        )
        if not approved:
            raise ApprovalDenied(f"Operator approval denied for action '{action}'")

    def _record(
        self,
        *,
        approval_id: str,
        action: str,
        target: str | None,
        agent: str | None,
        engagement: str | None,
        command: list[str] | None,
        approved: bool,
        reason: str,
        challenge: str,
    ) -> None:
        event: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": "operator_approval",
            "approval_id": approval_id,
            "engagement": engagement,
            "agent": agent,
            "action": action,
            "target": target,
            "approved": approved,
            "reason": reason,
            "challenge": challenge,
            "command": command,
            "operator": os.environ.get("PANDORA_OPERATOR") or getpass.getuser(),
            "pid": os.getpid(),
        }
        encoded = json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n"
        with self._write_lock:
            with self.audit_path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())