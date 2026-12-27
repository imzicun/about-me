from engimind.ingestion.chunking import chunk_text


def test_chunk_text_preserves_source_and_sequence():
    chunks = chunk_text(
        "alpha beta gamma delta",
        document_id="doc-1",
        filename="notes.pdf",
        page_number=2,
        words_per_chunk=2,
        overlap_words=0,
    )
    assert [chunk.text for chunk in chunks] == ["alpha beta", "gamma delta"]
    assert all(
        chunk.document_id == "doc-1" and chunk.page_number == 2
        for chunk in chunks
    )
