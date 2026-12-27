from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class DocumentRecord(BaseModel):
    document_id: str
    filename: str
    media_type: str
    workspace: Literal["student", "professional"]
    collection_id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)


class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    text: str
    page_number: int | None = None
    section: str | None = None
    ordinal: int
    collection_id: str
    source_sha256: str | None = None


class IngestionResult(BaseModel):
    document: DocumentRecord
    chunks_created: int
    warnings: list[str] = Field(default_factory=list)
