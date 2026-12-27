from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings
from engimind.schemas.documents import DocumentChunk
from engimind.storage.sqlite_index import SQLiteDocumentIndex


def test_delete_document_removes_its_chunks_only_from_selected_collection(tmp_path):
    index = SQLiteDocumentIndex(tmp_path / "index.sqlite3")
    index.add_chunks([
        DocumentChunk(
            chunk_id="a", document_id="doc-a", filename="a.txt",
            text="motor bearing", page_number=None, ordinal=0, collection_id="student:one",
        ),
        DocumentChunk(
            chunk_id="b", document_id="doc-b", filename="b.txt",
            text="motor bearing", page_number=None, ordinal=0, collection_id="student:one",
        ),
        DocumentChunk(
            chunk_id="c", document_id="doc-a", filename="a.txt",
            text="motor bearing", page_number=None, ordinal=0, collection_id="student:two",
        ),
    ])
    client = TestClient(create_app(
        settings=Settings(data_dir=tmp_path),
        document_index=index,
    ))
    response = client.delete(
        "/documents/doc-a",
        params={"collection_id": "one", "workspace": "student"},
    )
    assert response.status_code == 200
    assert response.json()["deleted_chunks"] == 1
    assert [hit["chunk"].chunk_id for hit in index.search("student:one", "bearing")] == ["b"]
    assert [hit["chunk"].chunk_id for hit in index.search("student:two", "bearing")] == ["c"]


class FailingVectorStore:
    def delete_document(self, collection_id, document_id):
        raise RuntimeError("Qdrant unavailable")


def test_vector_deletion_failure_does_not_remove_lexical_document(tmp_path):
    index = SQLiteDocumentIndex(tmp_path / "index.sqlite3")
    index.add_chunks([
        DocumentChunk(
            chunk_id="a",
            document_id="doc-a",
            filename="a.txt",
            text="motor bearing",
            page_number=None,
            ordinal=0,
            collection_id="student:one",
        )
    ])
    client = TestClient(
        create_app(
            settings=Settings(data_dir=tmp_path),
            document_index=index,
            vector_store=FailingVectorStore(),
        ),
        raise_server_exceptions=False,
    )

    response = client.delete(
        "/documents/doc-a",
        params={"collection_id": "one", "workspace": "student"},
    )

    assert response.status_code == 503
    assert [hit["chunk"].chunk_id for hit in index.search("student:one", "bearing")] == ["a"]
