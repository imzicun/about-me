from typing import Protocol


class LLMProvider(Protocol):
    def generate(self, *, system_prompt: str, user_prompt: str) -> str:
        """Generate a response from trusted instructions and untrusted evidence."""
