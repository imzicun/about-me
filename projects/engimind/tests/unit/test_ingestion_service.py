from engimind.ingestion.service import ingest_path_with_chunks


def test_text_ingestion_returns_traceable_chunks(tmp_path):
    source = tmp_path / "lecture.txt"
    source.write_text(
        "PID control uses proportional integral and derivative action.",
        encoding="utf-8",
    )
    result, chunks = ingest_path_with_chunks(
        source,
        workspace="student",
        collection_id="control-course",
    )
    assert result.document.filename == "lecture.txt"
    assert result.chunks_created == len(chunks)
    assert chunks[0].collection_id == "control-course"
    assert chunks[0].document_id == result.document.document_id
    assert len(chunks[0].source_sha256) == 64


def test_ingestion_accepts_stable_document_id_for_reproducible_benchmarks(tmp_path):
    source = tmp_path / "demo.txt"
    source.write_text("A proportional controller responds to current error.", encoding="utf-8")
    result, chunks = ingest_path_with_chunks(
        source,
        workspace="student",
        collection_id="control-demo",
        document_id="engimind-demo",
    )
    assert result.document.document_id == "engimind-demo"
    assert chunks[0].chunk_id == "engimind-demo:0:0"
