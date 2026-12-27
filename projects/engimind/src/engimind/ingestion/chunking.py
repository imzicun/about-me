from engimind.schemas.documents import DocumentChunk


def chunk_text(
    text: str,
    *,
    document_id: str,
    filename: str,
    page_number: int | None,
    collection_id: str = "default",
    words_per_chunk: int = 140,
    overlap_words: int = 25,
    source_sha256: str | None = None,
) -> list[DocumentChunk]:
    if words_per_chunk < 1:
        raise ValueError("words_per_chunk must be positive")
    if overlap_words < 0 or overlap_words >= words_per_chunk:
        raise ValueError("overlap_words must be non-negative and smaller than words_per_chunk")
    words = text.split()
    if not words:
        return []
    step = words_per_chunk - overlap_words
    chunks: list[DocumentChunk] = []
    for ordinal, start in enumerate(range(0, len(words), step)):
        body = " ".join(words[start : start + words_per_chunk])
        if not body:
            continue
        chunks.append(
            DocumentChunk(
                chunk_id=f"{document_id}:{page_number or 0}:{ordinal}",
                document_id=document_id,
                filename=filename,
                text=body,
                page_number=page_number,
                ordinal=ordinal,
                collection_id=collection_id,
                source_sha256=source_sha256,
            )
        )
        if start + words_per_chunk >= len(words):
            break
    return chunks
