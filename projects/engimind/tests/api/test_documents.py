from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings
from engimind.storage.sqlite_index import SQLiteDocumentIndex


def test_upload_indexes_text_for_later_retrieval(tmp_path):
    settings = Settings(data_dir=tmp_path, max_upload_bytes=10000)
    index = SQLiteDocumentIndex(tmp_path / "test.sqlite3")
    client = TestClient(create_app(settings=settings, document_index=index))
    response = client.post(
        "/documents",
        data={"workspace": "student", "collection_id": "robotics"},
        files={"file": ("notes.txt", b"PID control reduces steady state error.", "text/plain")},
    )
    assert response.status_code == 200
    assert response.json()["chunks_created"] == 1
    hits = index.search("student:robotics", "steady state error")
    assert hits[0]["chunk"].filename == "notes.txt"
