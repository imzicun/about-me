from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings


def test_conversation_history_is_scoped_and_exportable(tmp_path):
    client = TestClient(create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=10000)))
    payload = {
        "question": "What is a time constant?",
        "workspace": "student",
        "collection_id": "control",
        "tool_invocation": {
            "tool_name": "first_order_step_response",
            "arguments": {"gain": 1.0, "time_constant": 1.0, "duration": 2.0, "samples": 10},
        },
    }
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    conversation_id = response.json()["conversation_id"]

    listing = client.get(
        "/conversations",
        params={"workspace": "student", "collection_id": "control"},
    )
    assert listing.status_code == 200
    assert listing.json()["conversations"][0]["conversation_id"] == conversation_id

    detail = client.get(
        f"/conversations/{conversation_id}",
        params={"workspace": "student", "collection_id": "control"},
    )
    assert detail.status_code == 200
    assert detail.json()["messages"][0]["question"] == payload["question"]

    json_export = client.get(
        f"/conversations/{conversation_id}/export",
        params={"workspace": "student", "collection_id": "control", "format": "json"},
    )
    assert json_export.status_code == 200
    assert "attachment" in json_export.headers["content-disposition"]
    assert conversation_id in json_export.text

    csv_export = client.get(
        f"/conversations/{conversation_id}/export",
        params={"workspace": "student", "collection_id": "control", "format": "csv"},
    )
    assert csv_export.status_code == 200
    assert "question,answer" in csv_export.text
    assert payload["question"] in csv_export.text


def test_conversation_history_does_not_leak_between_collections(tmp_path):
    client = TestClient(create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=10000)))
    response = client.post(
        "/chat",
        json={
            "question": "Calculate a divider.",
            "workspace": "student",
            "collection_id": "collection-a",
            "tool_invocation": {
                "tool_name": "voltage_divider",
                "arguments": {"v_in": 12.0, "r_top": 1000.0, "r_bottom": 1000.0},
            },
        },
    )
    conversation_id = response.json()["conversation_id"]

    hidden = client.get(
        f"/conversations/{conversation_id}",
        params={"workspace": "student", "collection_id": "collection-b"},
    )
    assert hidden.status_code == 404

    listing = client.get(
        "/conversations",
        params={"workspace": "student", "collection_id": "collection-b"},
    )
    assert listing.status_code == 200
    assert listing.json()["conversations"] == []


def test_csv_export_neutralises_formula_like_user_text(tmp_path):
    client = TestClient(create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=10000)))
    payload = {
        "question": "=1+1",
        "workspace": "student",
        "collection_id": "control",
        "tool_invocation": {
            "tool_name": "voltage_divider",
            "arguments": {"v_in": 12.0, "r_top": 1000.0, "r_bottom": 1000.0},
        },
    }
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    conversation_id = response.json()["conversation_id"]

    export = client.get(
        f"/conversations/{conversation_id}/export",
        params={"workspace": "student", "collection_id": "control", "format": "csv"},
    )
    assert export.status_code == 200
    assert "'=1+1" in export.text
    assert "\\n=1+1" not in export.text
