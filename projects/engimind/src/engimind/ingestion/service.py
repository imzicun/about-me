import hashlib
from pathlib import Path
from uuid import uuid4

from engimind.ingestion.chunking import chunk_text
from engimind.ingestion.parsers import extract_file
from engimind.schemas.documents import DocumentChunk, DocumentRecord, IngestionResult


def ingest_path_with_chunks(
    path: Path,
    *,
    workspace: str,
    collection_id: str,
    filename: str | None = None,
    document_id: str | None = None,
) -> tuple[IngestionResult, list[DocumentChunk]]:
    suffix = path.suffix.lower()
    media_types = {
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".txt": "text/plain",
    }
    if suffix not in media_types:
        raise ValueError("Unsupported file type")
    display_filename = filename or path.name
    source_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    document_id = document_id or str(uuid4())
    record = DocumentRecord(
        document_id=document_id,
        filename=display_filename,
        media_type=media_types[suffix],
        workspace=workspace,
        collection_id=collection_id,
        metadata={"sha256": source_sha256},
    )
    chunks = []
    for page_number, extracted_text in extract_file(path, suffix):
        chunks.extend(
            chunk_text(
                extracted_text,
                document_id=document_id,
                filename=display_filename,
                page_number=page_number,
                collection_id=collection_id,
                source_sha256=source_sha256,
            )
        )
    warnings = []
    if suffix == ".pdf" and not chunks:
        warnings.append("Scanned PDFs require OCR; OCR is not enabled in this release.")
    result = IngestionResult(
        document=record,
        chunks_created=len(chunks),
        warnings=warnings,
    )
    return result, chunks


def ingest_path(path: Path, *, workspace: str, collection_id: str) -> IngestionResult:
    result, _ = ingest_path_with_chunks(
        path,
        workspace=workspace,
        collection_id=collection_id,
    )
    return result
