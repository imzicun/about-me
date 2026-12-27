from pathlib import Path

import pytest

from engimind.ingestion.csv import inspect_csv


def test_inspect_csv_profiles_numeric_engineering_columns(tmp_path: Path):
    path = tmp_path / "motor-test.csv"
    path.write_text(
        "time_s,speed_rpm,current_a,mode\n"
        "0,1000,0.4,idle\n"
        "1,1200,0.6,run\n"
        "2,1400,0.8,run\n",
        encoding="utf-8",
    )

    profile = inspect_csv(path)

    assert profile.row_count == 3
    assert profile.columns == ("time_s", "speed_rpm", "current_a", "mode")
    assert profile.numeric_columns["speed_rpm"]["mean"] == pytest.approx(1200.0)
    assert profile.numeric_columns["current_a"]["maximum"] == pytest.approx(0.8)
    assert "mode" not in profile.numeric_columns
    assert profile.missing_values == {"time_s": 0, "speed_rpm": 0, "current_a": 0, "mode": 0}


def test_inspect_csv_reports_missing_values(tmp_path: Path):
    path = tmp_path / "readings.csv"
    path.write_text("sensor_a,sensor_b\n1,\n2,4\n,6\n", encoding="utf-8")

    profile = inspect_csv(path)

    assert profile.missing_values == {"sensor_a": 1, "sensor_b": 1}
    assert profile.numeric_columns["sensor_a"]["count"] == 2


@pytest.mark.parametrize(
    ("filename", "content", "message"),
    [
        ("empty.csv", "", "empty"),
        ("invalid.csv", b"\xff\xfe", "UTF-8"),
        ("ragged.csv", "a,b\n1,2\n3\n", "parse"),
    ],
)
def test_inspect_csv_rejects_invalid_files(
    tmp_path: Path, filename: str, content: str | bytes, message: str
):
    path = tmp_path / filename
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        inspect_csv(path)


def test_inspect_csv_rejects_duplicate_column_names(tmp_path: Path):
    path = tmp_path / "duplicate.csv"
    path.write_text("speed,speed\n1000,1100\n", encoding="utf-8")

    with pytest.raises(ValueError, match="duplicate"):
        inspect_csv(path)


def test_inspect_csv_enforces_row_limit(tmp_path: Path):
    path = tmp_path / "large.csv"
    path.write_text("value\n1\n2\n3\n", encoding="utf-8")

    with pytest.raises(ValueError, match="row limit"):
        inspect_csv(path, max_rows=2)
