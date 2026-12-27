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


def test_chat_can_run_explicit_allowlisted_voltage_divider_without_llm():
    client = TestClient(create_app())
    response = client.post(
        "/chat",
        json={
            "question": "Calculate the output voltage.",
            "workspace": "student",
            "collection_id": "circuits",
            "tool_invocation": {
                "tool_name": "voltage_divider",
                "arguments": {
                    "v_in": 12.0,
                    "r_top": 1000.0,
                    "r_bottom": 1000.0,
                },
            },
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["answer_status"] == "qualified"
    assert payload["tool_results"][0]["outputs"]["voltage_out_v"] == 6.0
    assert payload["citations"] == []
    assert payload["conversation_id"]
    assert "6.0 V" in payload["answer"]


def test_chat_rejects_unallowlisted_tool_invocation():
    client = TestClient(create_app())
    response = client.post(
        "/chat",
        json={
            "question": "Run this tool.",
            "workspace": "student",
            "collection_id": "circuits",
            "tool_invocation": {
                "tool_name": "execute_python",
                "arguments": {"code": "print(1)"},
            },
        },
    )
    assert response.status_code == 404


def test_chat_rejects_invalid_arguments_for_allowlisted_tool():
    client = TestClient(create_app())
    response = client.post(
        "/chat",
        json={
            "question": "Calculate the output voltage.",
            "workspace": "student",
            "collection_id": "circuits",
            "tool_invocation": {
                "tool_name": "voltage_divider",
                "arguments": {"v_in": 12.0, "r_top": -1.0, "r_bottom": 1000.0},
            },
        },
    )
    assert response.status_code == 422
