from typing import Literal

from pydantic import BaseModel, Field, field_validator

from engimind.schemas.tools import ToolInvocation

WorkspaceType = Literal["student", "professional"]


class Citation(BaseModel):
    document_id: str
    filename: str
    page_number: int | None = None
    chunk_id: str
    quoted_text: str
    source_sha256: str | None = None


class ToolResult(BaseModel):
    tool_name: str
    inputs: dict[str, object]
    outputs: dict[str, object]
    assumptions: list[str] = Field(default_factory=list)
    units: dict[str, str] = Field(default_factory=dict)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=8000)
    workspace: WorkspaceType
    collection_id: str = Field(min_length=1, max_length=128)
    conversation_id: str | None = None
    tool_invocation: ToolInvocation | None = None

    @field_validator("question", "collection_id")
    @classmethod
    def reject_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be blank")
        return value.strip()


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    answer_status: Literal["grounded", "qualified", "abstained"]
    tool_results: list[ToolResult] = Field(default_factory=list)
    trace_id: str
    conversation_id: str | None = None
