from pathlib import Path
from uuid import uuid4

from engimind.ingestion.chunking import chunk_text
from engimind.ingestion.parsers import extract_file
from engimind.schemas.documents import DocumentRecord, IngestionResult


def ingest_path(path: Path, *, workspace: str, collection_id: str) -> IngestionResult:
    suffix = path.suffix.lower()
    media_types = {
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".txt": "text/plain",
    }
    if suffix not in media_types:
        raise ValueError("Unsupported file type")
    document_id = str(uuid4())
    record = DocumentRecord(
        document_id=document_id,
        filename=path.name,
        media_type=media_types[suffix],
        workspace=workspace,
        collection_id=collection_id,
    )
    chunks = []
    for page_number, text in extract_file(path, suffix):
        chunks.extend(
            chunk_text(
                text,
                document_id=document_id,
                filename=path.name,
                page_number=page_number,
                collection_id=collection_id,
            )
        )
    warnings = []
    if suffix == ".pdf" and not chunks:
        warnings.append("Scanned PDFs require OCR; OCR is not enabled in this release.")
    return IngestionResult(
        document=record,
        chunks_created=len(chunks),
        warnings=warnings,
    )
