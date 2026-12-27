from fastapi.testclient import TestClient

from engimind.api.app import create_app


def test_chat_fails_closed_when_retrieval_and_llm_are_not_configured():
    client = TestClient(create_app())
    response = client.post(
        "/chat",
        json={
            "question": "Explain PID control",
            "workspace": "student",
            "collection_id": "course-1",
        },
    )
    assert response.status_code == 503
    assert "no model-only fallback" in response.json()["detail"]
