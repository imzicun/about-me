from collections.abc import Callable
from typing import Any


class ToolRegistry:
    """Explicit allowlist of callable deterministic engineering tools."""

    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., Any]] = {}

    def register(self, name: str, function: Callable[..., Any]) -> None:
        if not name or name in self._tools:
            raise ValueError("Tool name must be non-empty and unique")
        self._tools[name] = function

    def invoke(self, name: str, arguments: dict[str, Any]) -> Any:
        try:
            function = self._tools[name]
        except KeyError as exc:
            raise KeyError(f"Tool is not allowlisted: {name}") from exc
        if not isinstance(arguments, dict):
            raise TypeError("Tool arguments must be an object")
        return function(**arguments)

    def names(self) -> list[str]:
        return sorted(self._tools)
