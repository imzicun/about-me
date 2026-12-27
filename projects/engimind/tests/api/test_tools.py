from fastapi.testclient import TestClient

from engimind.api.app import create_app


def test_tool_api_runs_registered_voltage_divider():
    client = TestClient(create_app())
    response = client.post(
        "/tools/run",
        json={
            "tool_name": "voltage_divider",
            "arguments": {"v_in": 12.0, "r_top": 1000.0, "r_bottom": 1000.0},
        },
    )
    assert response.status_code == 200
    assert response.json()["outputs"]["voltage_out_v"] == 6.0


def test_tool_api_rejects_unregistered_tools():
    client = TestClient(create_app())
    response = client.post(
        "/tools/run",
        json={"tool_name": "execute_python", "arguments": {"code": "print(1)"}},
    )
    assert response.status_code == 404
