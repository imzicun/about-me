from engimind.retrieval.citations import build_citations, validate_citations
from engimind.schemas.documents import DocumentChunk


def make_chunk():
    return DocumentChunk(
        chunk_id="doc-1:1:0",
        document_id="doc-1",
        filename="control.pdf",
        text="A proportional controller produces an output proportional to error.",
        page_number=1,
        ordinal=0,
        collection_id="course-a",
    )


def test_citations_are_derived_from_retrieved_chunk_metadata():
    chunk = make_chunk()
    citations = build_citations([chunk])
    assert len(citations) == 1
    assert citations[0].filename == "control.pdf"
    assert citations[0].page_number == 1
    assert validate_citations(citations, [chunk])


def test_citation_validation_rejects_fabricated_chunk():
    chunk = make_chunk()
    citation = build_citations([chunk])[0].model_copy(update={"chunk_id": "fake"})
    assert not validate_citations([citation], [chunk])
