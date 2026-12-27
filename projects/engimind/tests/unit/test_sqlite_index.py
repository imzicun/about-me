from engimind.schemas.documents import DocumentChunk
from engimind.storage.sqlite_index import SQLiteDocumentIndex


def make_chunk(chunk_id, text, collection="course-a"):
    return DocumentChunk(
        chunk_id=chunk_id,
        document_id="doc-1",
        filename="notes.txt",
        text=text,
        page_number=1,
        ordinal=0,
        collection_id=collection,
    )


def test_index_persists_and_searches_only_requested_collection(tmp_path):
    db = tmp_path / "engimind.sqlite3"
    index = SQLiteDocumentIndex(db)
    index.add_chunks([make_chunk("a", "PID controller proportional gain")])
    index.add_chunks([make_chunk("b", "PID controller integral gain", "course-b")])
    reopened = SQLiteDocumentIndex(db)
    hits = reopened.search("course-a", "proportional gain")
    assert [hit["chunk"].chunk_id for hit in hits] == ["a"]
    assert reopened.search("course-a", "integral gain") == []


def test_delete_document_removes_searchable_chunks(tmp_path):
    index = SQLiteDocumentIndex(tmp_path / "engimind.sqlite3")
    index.add_chunks([make_chunk("a", "motor bearing vibration")])
    assert index.delete_document("course-a", "doc-1") == 1
    assert index.search("course-a", "bearing") == []
