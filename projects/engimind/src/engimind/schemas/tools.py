from pydantic import BaseModel, Field


class ToolInvocation(BaseModel):
    tool_name: str = Field(min_length=1, max_length=100)
    arguments: dict[str, object] = Field(default_factory=dict)
