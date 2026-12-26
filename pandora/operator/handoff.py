from __future__ import annotations

import json
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class HandoffRequest:
    id: str
    intent_id: str
    task_id: str
    question: str
    image_path: str = ""
    created_at: float = field(default_factory=time.time)
    resolved: bool = False
    resolved_at: float | None = None
    response: str = ""


@dataclass
class HandoffResponse:
    request_id: str
    response: str
    responded_at: float = field(default_factory=time.time)


class OperatorHandoff:
    """Manages operator handoff requests.

    When a worker is genuinely blocked (captcha, OTP, 2FA, environmental
    issue), it can request operator input. The intent pauses until the
    operator responds.

    This is the Pandora equivalent of Artex's ask_operator tool.
    """

    def __init__(self, storage_dir: str | Path):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._pending: dict[str, HandoffRequest] = {}
        self._responses: dict[str, HandoffResponse] = {}
        self._lock = threading.Lock()
        self._condition = threading.Condition(self._lock)

    def request(
        self,
        intent_id: str,
        task_id: str,
        question: str,
        image_path: str = "",
        timeout_seconds: float = 3600,
    ) -> HandoffResponse | None:
        """Request operator input. Blocks until response or timeout.

        Returns the response, or None on timeout.
        """
        request = HandoffRequest(
            id=str(uuid.uuid4()),
            intent_id=intent_id,
            task_id=task_id,
            question=question,
            image_path=image_path,
        )

        with self._condition:
            self._pending[request.id] = request
            self._save_request(request)
            self._condition.notify_all()

            # Wait for response
            deadline = time.time() + timeout_seconds
            while request.id not in self._responses:
                remaining = deadline - time.time()
                if remaining <= 0:
                    # Timeout
                    self._pending.pop(request.id, None)
                    return None
                self._condition.wait(timeout=min(remaining, 5))

            response = self._responses.pop(request.id)
            self._pending.pop(request.id, None)
            request.resolved = True
            request.resolved_at = time.time()
            request.response = response.response
            self._save_request(request)
            return response

    def respond(self, request_id: str, response: str) -> bool:
        """Provide a response to a pending request."""
        with self._condition:
            if request_id not in self._pending:
                return False
            self._responses[request_id] = HandoffResponse(
                request_id=request_id,
                response=response,
            )
            self._condition.notify_all()
            return True

    def pending_requests(self) -> list[HandoffRequest]:
        with self._lock:
            return list(self._pending.values())

    def get_request(self, request_id: str) -> HandoffRequest | None:
        with self._lock:
            return self._pending.get(request_id)

    def _save_request(self, request: HandoffRequest) -> None:
        path = self.storage_dir / f"{request.id}.json"
        data = {
            "id": request.id,
            "intent_id": request.intent_id,
            "task_id": request.task_id,
            "question": request.question,
            "image_path": request.image_path,
            "created_at": request.created_at,
            "resolved": request.resolved,
            "resolved_at": request.resolved_at,
            "response": request.response,
        }
        path.write_text(json.dumps(data, indent=2))

    def load_requests(self) -> list[dict]:
        """Load all handoff request records."""
        records = []
        for path in sorted(self.storage_dir.glob("*.json")):
            try:
                records.append(json.loads(path.read_text()))
            except Exception:
                pass
        return records