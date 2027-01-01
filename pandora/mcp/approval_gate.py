from __future__ import annotations

import getpass
import json
import os
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..exceptions import ApprovalDenied, ApprovalPending


@dataclass
class PendingApproval:
    approval_id: str
    action: str
    target: str | None
    agent: str | None
    engagement: str | None
    command: list[str] | None
    challenge: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict[str, Any]:
        return {
            "approval_id": self.approval_id,
            "action": self.action,
            "target": self.target,
            "agent": self.agent,
            "engagement": self.engagement,
            "command": self.command,
            "challenge": self.challenge,
            "created_at": self.created_at,
        }


class MCPApprovalGate:
    """Non-blocking, fail-closed approval gate for MCP-driven skill execution.

    PolicyEngine.require_approval(...) expects an `approval_manager` with a
    `.request(action, target, *, agent, engagement, command)` method. The
    existing pandora.core.approvals.ApprovalManager blocks on input() and
    is hard fail-closed whenever sys.stdin.isatty() is False - which is
    always the case under MCP, since stdin carries the JSON-RPC transport.
    Reusing it as-is would permanently deny every high-risk action with no
    way to ever approve it via MCP.

    This class implements the same call signature, but instead of
    blocking, it raises ApprovalPending on first request for a given
    (action, target, agent) key: the MCP service layer catches this and
    returns a structured "approval_required" response to the calling
    client, carrying an approval_id and an exact challenge phrase. A
    human operator (via the MCP client UI - NOT the model's own
    reasoning) must then call approve(approval_id, confirm_phrase) with
    the exact challenge text out of band. Only after that explicit,
    separate human confirmation does re-issuing the identical run_skill
    call succeed. This mirrors the existing CLI's exact-challenge-phrase
    anti-automation design and is deliberately NOT wired to any mechanism
    that would let the model auto-approve its own high-risk requests.

    Every pending/approve/deny transition is recorded as an append-only,
    fsync'd JSONL audit line, using the same schema discipline as
    ApprovalManager._record, but to a separate audit file so MCP-driven
    approvals never intermix with CLI-driven ones.
    """

    def __init__(self, audit_path: str | Path):
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        self._write_lock = threading.Lock()
        self._pending: dict[str, PendingApproval] = {}
        # One-time-use grants keyed by (action, target, agent), set by
        # approve() and consumed by the next matching request().
        self._granted: set[tuple[str, str | None, str | None]] = set()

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
        key = (action, target, agent)

        if key in self._granted:
            self._granted.discard(key)
            return

        target_value = target or "(no target)"
        challenge = f"APPROVE {action} {target_value}"
        approval_id = str(uuid.uuid4())

        pending = PendingApproval(
            approval_id=approval_id,
            action=action,
            target=target,
            agent=agent,
            engagement=engagement,
            command=command,
            challenge=challenge,
        )
        self._pending[approval_id] = pending

        self._record(
            approval_id=approval_id,
            action=action,
            target=target,
            agent=agent,
            engagement=engagement,
            command=command,
            event="pending_created",
            challenge=challenge,
        )

        raise ApprovalPending(
            approval_id=approval_id,
            action=action,
            target=target,
            agent=agent,
            engagement=engagement,
            command=command,
            challenge=challenge,
        )

    def approve(self, approval_id: str, confirm_phrase: str) -> PendingApproval:
        """Grant a pending approval. Raises ApprovalDenied on unknown id or
        a confirm_phrase that does not exactly match the recorded challenge.
        """
        pending = self._pending.get(approval_id)
        if pending is None:
            raise ApprovalDenied(f"No pending approval with id '{approval_id}'")

        if confirm_phrase.strip() != pending.challenge:
            del self._pending[approval_id]
            self._record(
                approval_id=pending.approval_id,
                action=pending.action,
                target=pending.target,
                agent=pending.agent,
                engagement=pending.engagement,
                command=pending.command,
                event="denied_mismatched_confirmation",
                challenge=pending.challenge,
            )
            raise ApprovalDenied(
                f"Confirmation phrase did not match for approval '{approval_id}'"
            )

        del self._pending[approval_id]
        self._granted.add((pending.action, pending.target, pending.agent))
        self._record(
            approval_id=pending.approval_id,
            action=pending.action,
            target=pending.target,
            agent=pending.agent,
            engagement=pending.engagement,
            command=pending.command,
            event="approved_by_operator",
            challenge=pending.challenge,
        )
        return pending

    def deny(self, approval_id: str, reason: str = "operator denied") -> PendingApproval:
        pending = self._pending.get(approval_id)
        if pending is None:
            raise ApprovalDenied(f"No pending approval with id '{approval_id}'")

        del self._pending[approval_id]
        self._record(
            approval_id=pending.approval_id,
            action=pending.action,
            target=pending.target,
            agent=pending.agent,
            engagement=pending.engagement,
            command=pending.command,
            event="denied_by_operator",
            challenge=pending.challenge,
            extra={"reason": reason},
        )
        return pending

    def list_pending(self) -> list[dict[str, Any]]:
        return [p.to_dict() for p in self._pending.values()]

    def _record(
        self,
        *,
        approval_id: str,
        action: str,
        target: str | None,
        agent: str | None,
        engagement: str | None,
        command: list[str] | None,
        event: str,
        challenge: str,
        extra: dict[str, Any] | None = None,
    ) -> None:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": "mcp_operator_approval",
            "reason": event,
            "approval_id": approval_id,
            "engagement": engagement,
            "agent": agent,
            "action": action,
            "target": target,
            "challenge": challenge,
            "command": command,
            "operator": os.environ.get("PANDORA_OPERATOR") or getpass.getuser(),
            "pid": os.getpid(),
        }
        if extra:
            payload.update(extra)
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
        with self._write_lock:
            with self.audit_path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())