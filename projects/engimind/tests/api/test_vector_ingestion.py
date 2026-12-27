from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings


class FakeEmbeddingProvider:
    def embed_documents(self, texts):
        return [[float(len(text)), 1.0] for text in texts]


class FakeVectorStore:
    def __init__(self):
        self.upserts = []

    def upsert(self, chunks, vectors):
        self.upserts.append((chunks, vectors))
        return len(chunks)


def test_upload_indexes_chunks_in_lexical_and_vector_stores(tmp_path):
    vector_store = FakeVectorStore()
    client = TestClient(create_app(
        settings=Settings(data_dir=tmp_path),
        vector_store=vector_store,
        embedding_provider=FakeEmbeddingProvider(),
    ))
    response = client.post(
        "/documents",
        data={"workspace": "student", "collection_id": "robotics"},
        files={"file": ("notes.txt", b"PID control reduces steady state error.", "text/plain")},
    )
    assert response.status_code == 200
    assert len(vector_store.upserts) == 1
    chunks, vectors = vector_store.upserts[0]
    assert len(chunks) == len(vectors) == 1
    assert chunks[0].collection_id == "student:robotics"
