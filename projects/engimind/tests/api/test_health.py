from fastapi.testclient import TestClient

from engimind.api.app import create_app


def test_health_does_not_require_llm_credentials():
    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
