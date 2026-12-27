import json

import pytest

from engimind.evaluation.dataset import load_jsonl


def test_load_jsonl_validates_and_defaults_answerability(tmp_path):
    path = tmp_path / "questions.jsonl"
    path.write_text(
        json.dumps({
            "question": "What is PID?",
            "collection_id": "control",
            "expected_chunk_ids": ["pid:0:0"],
        }) + "\n",
        encoding="utf-8",
    )
    records = load_jsonl(path)
    assert records[0]["answerable"] is True


@pytest.mark.parametrize(
    "record",
    [
        {"question": "", "collection_id": "control", "expected_chunk_ids": []},
        {"question": "Q", "collection_id": "", "expected_chunk_ids": []},
        {
            "question": "Q",
            "collection_id": "control",
            "expected_chunk_ids": ["x"],
            "answerable": False,
        },
        {
            "question": "Q",
            "collection_id": "control",
            "expected_chunk_ids": [],
            "answerable": True,
        },
        {"question": "Q", "collection_id": "control", "expected_chunk_ids": ["x", "x"]},
        {"question": "Q", "collection_id": "control", "expected_chunk_ids": [], "answerable": "no"},
    ],
)
def test_load_jsonl_rejects_invalid_schema(tmp_path, record):
    path = tmp_path / "invalid.jsonl"
    path.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(ValueError):
        load_jsonl(path)


def test_load_jsonl_rejects_empty_dataset(tmp_path):
    path = tmp_path / "empty.jsonl"
    path.write_text("\n", encoding="utf-8")
    with pytest.raises(ValueError, match="at least one"):
        load_jsonl(path)
