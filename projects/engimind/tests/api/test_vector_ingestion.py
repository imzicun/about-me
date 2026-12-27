from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings
from engimind.storage.sqlite_index import SQLiteDocumentIndex


class FakeEmbeddingProvider:
    def embed_documents(self, texts):
        return [[float(len(text)), 1.0] for text in texts]


class FakeVectorStore:
    def __init__(self):
        self.upserts = []

    def upsert(self, chunks, vectors):
        self.upserts.append((chunks, vectors))
        return len(chunks)


class FailingVectorStore:
    def upsert(self, chunks, vectors):
        raise RuntimeError("Qdrant unavailable")


def upload(client):
    return client.post(
        "/documents",
        data={"workspace": "student", "collection_id": "robotics"},
        files={"file": ("notes.txt", b"PID control reduces steady state error.", "text/plain")},
    )


def test_upload_indexes_chunks_in_lexical_and_vector_stores(tmp_path):
    vector_store = FakeVectorStore()
    client = TestClient(create_app(
        settings=Settings(data_dir=tmp_path),
        vector_store=vector_store,
        embedding_provider=FakeEmbeddingProvider(),
    ))
    response = upload(client)
    assert response.status_code == 200
    assert len(vector_store.upserts) == 1
    chunks, vectors = vector_store.upserts[0]
    assert len(chunks) == len(vectors) == 1
    assert chunks[0].collection_id == "student:robotics"
    assert chunks[0].filename == "notes.txt"


def test_vector_failure_does_not_leave_lexical_document_indexed(tmp_path):
    index = SQLiteDocumentIndex(tmp_path / "engimind.sqlite3")
    client = TestClient(create_app(
        settings=Settings(data_dir=tmp_path),
        document_index=index,
        vector_store=FailingVectorStore(),
        embedding_provider=FakeEmbeddingProvider(),
    ))
    response = upload(client)
    assert response.status_code == 503
    assert index.search("student:robotics", "PID control") == []
