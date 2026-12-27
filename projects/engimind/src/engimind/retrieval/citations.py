from engimind.schemas.chat import Citation
from engimind.schemas.documents import DocumentChunk


def build_citations(chunks: list[DocumentChunk]) -> list[Citation]:
    citations = []
    seen: set[str] = set()
    for chunk in chunks:
        if chunk.chunk_id in seen:
            continue
        seen.add(chunk.chunk_id)
        citations.append(
            Citation(
                document_id=chunk.document_id,
                filename=chunk.filename,
                page_number=chunk.page_number,
                chunk_id=chunk.chunk_id,
                quoted_text=chunk.text[:500],
                source_sha256=chunk.source_sha256,
            )
        )
    return citations


def validate_citations(
    citations: list[Citation], retrieved: list[DocumentChunk]
) -> bool:
    source_by_id = {chunk.chunk_id: chunk for chunk in retrieved}
    for citation in citations:
        source = source_by_id.get(citation.chunk_id)
        if source is None:
            return False
        if (
            citation.document_id != source.document_id
            or citation.filename != source.filename
            or citation.page_number != source.page_number
            or citation.quoted_text != source.text[:500]
            or citation.source_sha256 != source.source_sha256
        ):
            return False
    return True
