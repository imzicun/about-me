import httpx
import pytest

from engimind.config import Settings
from engimind.llm.provider import OpenAICompatibleProvider


def _response(status_code: int, url: str, **kwargs) -> httpx.Response:
    """Build a realistic HTTPX response, including its originating request."""
    request = httpx.Request("POST", url)
    return httpx.Response(status_code, request=request, **kwargs)


def test_provider_sends_openai_compatible_chat_completion_request(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return _response(
            200,
            url,
            json={"choices": [{"message": {"content": "  Grounded answer  "}}]},
        )

    monkeypatch.setattr(httpx, "post", fake_post)
    provider = OpenAICompatibleProvider(
        Settings(
            llm_base_url="https://llm.example/v1/",
            llm_model="engineering-model",
            llm_api_key="test-llm-secret",
        )
    )

    answer = provider.generate(system_prompt="system", user_prompt="question")

    assert answer == "Grounded answer"
    assert captured["url"] == "https://llm.example/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-llm-secret"
    assert captured["json"]["model"] == "engineering-model"
    assert captured["json"]["messages"] == [
        {"role": "system", "content": "system"},
        {"role": "user", "content": "question"},
    ]


def test_provider_omits_authorization_header_without_api_key(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured.update(kwargs)
        return _response(
            200,
            url,
            json={"choices": [{"message": {"content": "Answer"}}]},
        )

    monkeypatch.setattr(httpx, "post", fake_post)
    provider = OpenAICompatibleProvider(
        Settings(llm_base_url="https://llm.example/v1", llm_model="model")
    )

    assert provider.generate(system_prompt="system", user_prompt="question") == "Answer"
    assert "Authorization" not in captured["headers"]


def test_provider_rejects_invalid_response_schema(monkeypatch):
    monkeypatch.setattr(
        httpx,
        "post",
        lambda url, **kwargs: _response(200, url, json={"choices": []}),
    )
    provider = OpenAICompatibleProvider(
        Settings(llm_base_url="https://llm.example/v1", llm_model="model")
    )

    with pytest.raises(ValueError, match="invalid response schema"):
        provider.generate(system_prompt="system", user_prompt="question")


def test_provider_rejects_empty_answer(monkeypatch):
    monkeypatch.setattr(
        httpx,
        "post",
        lambda url, **kwargs: _response(
            200,
            url,
            json={"choices": [{"message": {"content": "   "}}]},
        ),
    )
    provider = OpenAICompatibleProvider(
        Settings(llm_base_url="https://llm.example/v1", llm_model="model")
    )

    with pytest.raises(ValueError, match="empty answer"):
        provider.generate(system_prompt="system", user_prompt="question")


def test_provider_propagates_http_errors(monkeypatch):
    monkeypatch.setattr(
        httpx,
        "post",
        lambda url, **kwargs: _response(503, url),
    )
    provider = OpenAICompatibleProvider(
        Settings(llm_base_url="https://llm.example/v1", llm_model="model")
    )

    with pytest.raises(httpx.HTTPStatusError):
        provider.generate(system_prompt="system", user_prompt="question")
