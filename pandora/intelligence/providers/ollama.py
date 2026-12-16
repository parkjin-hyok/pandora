from __future__ import annotations

import json
import time

import httpx

from ..base import IntelligenceProvider
from ..exceptions import (
    InferenceTimeout,
    InvalidModelResponse,
    ProviderUnavailable,
)
from ..schemas import IntelligenceRequest, IntelligenceResponse


class OllamaProvider(IntelligenceProvider):
    name = "ollama"

    def __init__(
        self,
        endpoint: str,
        model: str,
        timeout: int = 120,
    ):
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.timeout = timeout

    def healthcheck(self) -> bool:
        try:
            response = httpx.get(
                f"{self.endpoint}/api/tags",
                timeout=5,
            )
            response.raise_for_status()
            models = response.json().get("models", [])
            return any(
                item.get("name", "").split(":")[0] == self.model.split(":")[0]
                for item in models
            )
        except (httpx.HTTPError, ValueError):
            return False

    def generate(
        self,
        request: IntelligenceRequest,
    ) -> IntelligenceResponse:
        messages = []

        if request.system_prompt:
            messages.append({
                "role": "system",
                "content": request.system_prompt,
            })

        messages.append({
            "role": "user",
            "content": json.dumps({
                "task": request.task,
                "objective": request.objective,
                "agent": request.agent,
                "context": request.context,
            }, ensure_ascii=False),
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens,
            },
        }

        started = time.monotonic()

        try:
            response = httpx.post(
                f"{self.endpoint}/api/chat",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            result = response.json()
        except httpx.TimeoutException as exc:
            raise InferenceTimeout(
                f"Ollama inference exceeded {self.timeout}s"
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise ProviderUnavailable(
                f"Ollama request failed: {exc}"
            ) from exc

        content = (
            result.get("message", {}).get("content", "")
        ).strip()

        if not content:
            raise InvalidModelResponse(
                "Ollama returned an empty response"
            )

        structured = None

        try:
            structured = json.loads(content)
        except json.JSONDecodeError:
            pass

        return IntelligenceResponse(
            content=content,
            provider=self.name,
            model=self.model,
            structured=structured,
            duration_seconds=time.monotonic() - started,
        )
