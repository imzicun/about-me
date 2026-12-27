from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings


def test_document_upload_rejects_content_over_configured_limit(tmp_path):
    client = TestClient(
        create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=8))
    )

    response = client.post(
        "/documents",
        data={"workspace": "student", "collection_id": "security"},
        files={"file": ("notes.txt", b"123456789", "text/plain")},
    )

    assert response.status_code == 413


def test_document_upload_rejects_unsupported_extension(tmp_path):
    client = TestClient(
        create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=100))
    )

    response = client.post(
        "/documents",
        data={"workspace": "student", "collection_id": "security"},
        files={"file": ("payload.py", b"print('not executed')", "text/plain")},
    )

    assert response.status_code == 415


def test_document_upload_rejects_pdf_extension_with_non_pdf_content(tmp_path):
    client = TestClient(
        create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=100))
    )

    response = client.post(
        "/documents",
        data={"workspace": "student", "collection_id": "security"},
        files={"file": ("payload.pdf", b"not a PDF document", "application/pdf")},
    )

    assert response.status_code == 422


def test_document_upload_rejects_unsupported_workspace(tmp_path):
    client = TestClient(
        create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=100))
    )

    response = client.post(
        "/documents",
        data={"workspace": "admin", "collection_id": "security"},
        files={"file": ("notes.txt", b"engineering notes", "text/plain")},
    )

    assert response.status_code == 422
