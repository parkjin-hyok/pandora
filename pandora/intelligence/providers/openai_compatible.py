from __future__ import annotations

import time

import httpx

from ..base import IntelligenceProvider
from ..exceptions import (
    InferenceTimeout,
    InvalidModelResponse,
    ProviderUnavailable,
)
from ..schemas import IntelligenceRequest, IntelligenceResponse


class OpenAICompatibleProvider(IntelligenceProvider):
    name = "openai-compatible"

    def __init__(
        self,
        endpoint: str,
        model: str,
        api_key: str | None = None,
        timeout: int = 120,
    ):
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def healthcheck(self) -> bool:
        try:
            response = httpx.get(
                f"{self.endpoint}/models",
                headers=self._headers(),
                timeout=5,
            )
            response.raise_for_status()
            return True
        except httpx.HTTPError:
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
            "content": (
                f"Task: {request.task}\n"
                f"Objective: {request.objective}\n"
                f"Agent: {request.agent}\n"
                f"Context: {request.context}"
            ),
        })

        started = time.monotonic()

        try:
            response = httpx.post(
                f"{self.endpoint}/chat/completions",
                headers=self._headers(),
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
        except httpx.TimeoutException as exc:
            raise InferenceTimeout(str(exc)) from exc
        except (httpx.HTTPError, ValueError, KeyError, IndexError) as exc:
            raise ProviderUnavailable(str(exc)) from exc

        if not isinstance(content, str) or not content.strip():
            raise InvalidModelResponse("Provider returned empty content")

        return IntelligenceResponse(
            content=content.strip(),
            provider=self.name,
            model=self.model,
            duration_seconds=time.monotonic() - started,
        )
