from qdrant_client import QdrantClient

from engimind.retrieval.qdrant_store import QdrantStore
from engimind.schemas.documents import DocumentChunk


def make_chunk(chunk_id: str, collection_id: str) -> DocumentChunk:
    return DocumentChunk(
        chunk_id=chunk_id,
        document_id=f"document-{chunk_id}",
        filename="notes.txt",
        text=f"Evidence for {collection_id}",
        page_number=1,
        ordinal=0,
        collection_id=collection_id,
    )


def test_qdrant_store_upserts_searches_scoped_payload_and_deletes(monkeypatch):
    client = QdrantClient(":memory:")
    monkeypatch.setattr(
        "engimind.retrieval.qdrant_store.QdrantClient",
        lambda **kwargs: client,
    )
    store = QdrantStore(
        url="http://unused",
        collection_name="engimind-test",
        vector_size=2,
    )
    student_chunk = make_chunk("student-1", "student:control")
    professional_chunk = make_chunk("professional-1", "professional:control")

    assert store.upsert(
        [student_chunk, professional_chunk],
        [[1.0, 0.0], [0.0, 1.0]],
    ) == 2

    student_hits = store.search([1.0, 0.0], collection_id="student:control")
    assert len(student_hits) == 1
    assert student_hits[0]["payload"]["chunk_id"] == "student-1"

    assert store.delete_document("student:control", "document-student-1") is True
    assert store.search([1.0, 0.0], collection_id="student:control") == []
    assert len(store.search([0.0, 1.0], collection_id="professional:control")) == 1

    client.close()
