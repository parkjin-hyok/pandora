from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import httpx
import pytest

from pandora.intelligence.exceptions import (
    InferenceTimeout,
    InvalidModelResponse,
    IntelligenceError,
    ProviderUnavailable,
)
from pandora.intelligence.manager import IntelligenceManager
from pandora.intelligence.providers.ollama import OllamaProvider
from pandora.intelligence.providers.openai_compatible import (
    OpenAICompatibleProvider,
)
from pandora.intelligence.schemas import IntelligenceRequest


def _request() -> IntelligenceRequest:
    return IntelligenceRequest(task="recon", objective="enumerate hosts")


class TestIntelligenceManager:
    def test_ask_when_disabled_falls_back_to_none_by_default(self):
        manager = IntelligenceManager(provider=None, enabled=False)
        assert manager.ask(_request()) is None

    def test_ask_with_no_provider_falls_back_to_none(self):
        manager = IntelligenceManager(provider=None, enabled=True)
        assert manager.ask(_request()) is None

    def test_ask_when_unavailable_raises_if_fallback_is_not_continue(self):
        manager = IntelligenceManager(provider=None, enabled=False, fallback="raise")
        with pytest.raises(IntelligenceError):
            manager.ask(_request())

    def test_ask_returns_provider_response_when_available(self):
        provider = MagicMock()
        provider.generate.return_value = "ok-response"
        manager = IntelligenceManager(provider=provider, enabled=True)
        assert manager.ask(_request()) == "ok-response"
        provider.generate.assert_called_once()

    def test_ask_swallows_intelligence_error_with_default_fallback(self):
        provider = MagicMock()
        provider.generate.side_effect = IntelligenceError("boom")
        manager = IntelligenceManager(provider=provider, enabled=True)
        assert manager.ask(_request()) is None

    def test_ask_reraises_intelligence_error_when_fallback_is_raise(self):
        provider = MagicMock()
        provider.generate.side_effect = IntelligenceError("boom")
        manager = IntelligenceManager(provider=provider, enabled=True, fallback="raise")
        with pytest.raises(IntelligenceError):
            manager.ask(_request())

    def test_available_false_when_disabled_or_no_provider(self):
        assert IntelligenceManager(provider=None, enabled=True).available is False
        provider = MagicMock()
        assert IntelligenceManager(provider=provider, enabled=False).available is False

    def test_available_reflects_provider_healthcheck(self):
        provider = MagicMock()
        provider.healthcheck.return_value = True
        assert IntelligenceManager(provider=provider, enabled=True).available is True

        provider.healthcheck.return_value = False
        assert IntelligenceManager(provider=provider, enabled=True).available is False

    def test_available_is_false_when_healthcheck_raises(self):
        provider = MagicMock()
        provider.healthcheck.side_effect = RuntimeError("connection refused")
        manager = IntelligenceManager(provider=provider, enabled=True)
        assert manager.available is False


def _httpx_response(json_data=None, status_code=200, raise_exc=None):
    response = MagicMock(spec=httpx.Response)
    response.status_code = status_code
    if raise_exc is not None:
        response.raise_for_status.side_effect = raise_exc
    else:
        response.raise_for_status.return_value = None
    response.json.return_value = json_data or {}
    return response


class TestOllamaProvider:
    def test_healthcheck_matches_model_ignoring_tag_suffix(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3:8b")
        response = _httpx_response({"models": [{"name": "llama3:70b"}]})
        with patch("httpx.get", return_value=response) as mock_get:
            assert provider.healthcheck() is True
            mock_get.assert_called_once()

    def test_healthcheck_false_when_model_absent(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3")
        response = _httpx_response({"models": [{"name": "mistral"}]})
        with patch("httpx.get", return_value=response):
            assert provider.healthcheck() is False

    def test_healthcheck_false_on_http_error(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3")
        with patch("httpx.get", side_effect=httpx.ConnectError("refused")):
            assert provider.healthcheck() is False

    def test_generate_success_parses_structured_json_content(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3")
        payload = {"finding": "open port 22"}
        response = _httpx_response(
            {"message": {"content": json.dumps(payload)}}
        )
        with patch("httpx.post", return_value=response):
            result = provider.generate(_request())
        assert result.structured == payload
        assert result.provider == "ollama"
        assert result.model == "llama3"

    def test_generate_success_with_non_json_content_leaves_structured_none(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3")
        response = _httpx_response({"message": {"content": "plain text answer"}})
        with patch("httpx.post", return_value=response):
            result = provider.generate(_request())
        assert result.structured is None
        assert result.content == "plain text answer"

    def test_generate_raises_inference_timeout(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3")
        with patch("httpx.post", side_effect=httpx.TimeoutException("timed out")):
            with pytest.raises(InferenceTimeout):
                provider.generate(_request())

    def test_generate_raises_provider_unavailable_on_http_error(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3")
        with patch("httpx.post", side_effect=httpx.ConnectError("refused")):
            with pytest.raises(ProviderUnavailable):
                provider.generate(_request())

    def test_generate_raises_invalid_model_response_on_empty_content(self):
        provider = OllamaProvider(endpoint="http://localhost:11434", model="llama3")
        response = _httpx_response({"message": {"content": "   "}})
        with patch("httpx.post", return_value=response):
            with pytest.raises(InvalidModelResponse):
                provider.generate(_request())


class TestOpenAICompatibleProvider:
    def test_healthcheck_true_on_success(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1", model="gpt-x"
        )
        response = _httpx_response({})
        with patch("httpx.get", return_value=response):
            assert provider.healthcheck() is True

    def test_healthcheck_false_on_http_error(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1", model="gpt-x"
        )
        with patch("httpx.get", side_effect=httpx.ConnectError("refused")):
            assert provider.healthcheck() is False

    def test_headers_include_bearer_token_when_api_key_set(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1",
            model="gpt-x",
            api_key="secret-key",
        )
        assert provider._headers()["Authorization"] == "Bearer secret-key"

    def test_headers_omit_authorization_without_api_key(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1", model="gpt-x"
        )
        assert "Authorization" not in provider._headers()

    def test_generate_success(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1", model="gpt-x"
        )
        response = _httpx_response(
            {"choices": [{"message": {"content": "hello world"}}]}
        )
        with patch("httpx.post", return_value=response):
            result = provider.generate(_request())
        assert result.content == "hello world"
        assert result.provider == "openai-compatible"

    def test_generate_raises_provider_unavailable_on_malformed_response(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1", model="gpt-x"
        )
        response = _httpx_response({"unexpected": "shape"})
        with patch("httpx.post", return_value=response):
            with pytest.raises(ProviderUnavailable):
                provider.generate(_request())

    def test_generate_raises_inference_timeout(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1", model="gpt-x"
        )
        with patch("httpx.post", side_effect=httpx.TimeoutException("timed out")):
            with pytest.raises(InferenceTimeout):
                provider.generate(_request())

    def test_generate_raises_invalid_model_response_on_empty_content(self):
        provider = OpenAICompatibleProvider(
            endpoint="http://localhost:8080/v1", model="gpt-x"
        )
        response = _httpx_response(
            {"choices": [{"message": {"content": "  "}}]}
        )
        with patch("httpx.post", return_value=response):
            with pytest.raises(InvalidModelResponse):
                provider.generate(_request())