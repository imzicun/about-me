import pytest

from engimind.tools.registry import ToolRegistry


def test_registry_only_invokes_registered_tools():
    registry = ToolRegistry()
    registry.register("double", lambda value: value * 2)
    assert registry.invoke("double", {"value": 4}) == 8
    with pytest.raises(KeyError):
        registry.invoke("arbitrary_code", {})
