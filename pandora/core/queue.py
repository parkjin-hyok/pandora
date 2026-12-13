from collections import deque
from dataclasses import dataclass
from typing import Any


@dataclass
class Task:
    name: str
    payload: dict[str, Any]


class TaskQueue:
    def __init__(self):
        self._queue = deque()

    def enqueue(self, task: Task) -> None:
        self._queue.append(task)

    def dequeue(self) -> Task | None:
        if not self._queue:
            return None
        return self._queue.popleft()

    def is_empty(self) -> bool:
        return len(self._queue) == 0

    def size(self) -> int:
        return len(self._queue)
