import httpx

from engimind.config import Settings


class OpenAICompatibleProvider:
    """Minimal OpenAI-compatible chat-completions adapter."""

    def __init__(self, settings: Settings, timeout_seconds: float = 45.0):
        if not settings.llm_base_url or not settings.llm_model:
            raise ValueError("LLM base URL and model must be configured")
        self.base_url = settings.llm_base_url.rstrip("/")
        self.model = settings.llm_model
        self.api_key = settings.llm_api_key.get_secret_value() if settings.llm_api_key else None
        self.timeout_seconds = timeout_seconds

    def generate(self, *, system_prompt: str, user_prompt: str) -> str:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.1,
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()
        try:
            answer = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("LLM provider returned an invalid response schema") from exc
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("LLM provider returned an empty answer")
        return answer.strip()
