import json
from pathlib import Path


def load_jsonl(path: Path) -> list[dict[str, object]]:
    records = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSONL on line {line_number}") from exc
        if not isinstance(record, dict):
            raise ValueError(f"Line {line_number} must contain a JSON object")
        question = record.get("question")
        collection_id = record.get("collection_id")
        expected = record.get("expected_chunk_ids", [])
        answerable = record.get("answerable", bool(expected))
        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"Line {line_number} needs a non-empty question string")
        if not isinstance(collection_id, str) or not collection_id.strip():
            raise ValueError(f"Line {line_number} needs a non-empty collection_id string")
        if not isinstance(expected, list) or not all(
            isinstance(item, str) and item.strip() for item in expected
        ):
            raise ValueError(
                f"Line {line_number} expected_chunk_ids must be a list of non-empty strings"
            )
        if len(expected) != len(set(expected)):
            raise ValueError(f"Line {line_number} expected_chunk_ids must be unique")
        if not isinstance(answerable, bool):
            raise ValueError(f"Line {line_number} answerable must be a boolean")
        if answerable and not expected:
            raise ValueError(f"Line {line_number} answerable records need expected_chunk_ids")
        if not answerable and expected:
            raise ValueError(
                f"Line {line_number} unanswerable records must have no expected_chunk_ids"
            )
        record["answerable"] = answerable
        records.append(record)
    if not records:
        raise ValueError("Benchmark dataset must contain at least one record")
    return records
