from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings


def test_api_routes_require_configured_api_key(tmp_path):
    client = TestClient(
        create_app(
            settings=Settings(
                data_dir=tmp_path,
                api_key="test-secret-key",
            )
        )
    )

    unauthorised = client.get(
        "/conversations",
        params={"workspace": "student", "collection_id": "demo"},
    )
    assert unauthorised.status_code == 401

    invalid = client.get(
        "/conversations",
        params={"workspace": "student", "collection_id": "demo"},
        headers={"x-api-key": "wrong-key"},
    )
    assert invalid.status_code == 401

    authorised = client.get(
        "/conversations",
        params={"workspace": "student", "collection_id": "demo"},
        headers={"x-api-key": "test-secret-key"},
    )
    assert authorised.status_code == 200


def test_health_endpoint_remains_available_with_api_key_enabled(tmp_path):
    client = TestClient(
        create_app(
            settings=Settings(
                data_dir=tmp_path,
                api_key="test-secret-key",
            )
        )
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_production_requires_api_key(tmp_path):
    try:
        create_app(settings=Settings(data_dir=tmp_path, environment="production"))
    except ValueError as exc:
        assert "ENGIMIND_API_KEY" in str(exc)
    else:
        raise AssertionError("Production configuration without an API key must fail")


def test_empty_api_key_disables_authentication_in_development(tmp_path):
    client = TestClient(
        create_app(
            settings=Settings(
                data_dir=tmp_path,
                environment="development",
                api_key="",
            )
        )
    )

    response = client.get(
        "/conversations",
        params={"workspace": "student", "collection_id": "demo"},
    )

    assert response.status_code == 200


def test_production_rejects_empty_api_key(tmp_path):
    try:
        create_app(
            settings=Settings(
                data_dir=tmp_path,
                environment="production",
                api_key="",
            )
        )
    except ValueError as exc:
        assert "ENGIMIND_API_KEY" in str(exc)
    else:
        raise AssertionError("Production configuration with an empty API key must fail")
