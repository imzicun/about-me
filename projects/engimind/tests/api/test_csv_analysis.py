from fastapi.testclient import TestClient

from engimind.api.app import create_app
from engimind.config import Settings


def test_csv_analysis_endpoint_returns_numeric_profiles(tmp_path):
    client = TestClient(create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=10000)))
    response = client.post(
        "/analysis/csv",
        files={
            "file": (
                "motor-test.csv",
                b"time_s,speed_rpm,current_a\n0,1000,0.4\n1,1200,0.6\n2,1400,0.8\n",
                "text/csv",
            )
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["filename"] == "motor-test.csv"
    assert result["row_count"] == 3
    assert result["numeric_columns"]["speed_rpm"]["mean"] == 1200.0
    assert result["numeric_columns"]["current_a"]["maximum"] == 0.8


def test_csv_analysis_endpoint_rejects_non_csv_upload(tmp_path):
    client = TestClient(create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=10000)))
    response = client.post(
        "/analysis/csv",
        files={"file": ("notes.txt", b"not a csv", "text/plain")},
    )

    assert response.status_code == 415


def test_csv_analysis_endpoint_enforces_upload_limit(tmp_path):
    client = TestClient(create_app(settings=Settings(data_dir=tmp_path, max_upload_bytes=8)))
    response = client.post(
        "/analysis/csv",
        files={"file": ("readings.csv", b"value\n123456789\n", "text/csv")},
    )

    assert response.status_code == 413
