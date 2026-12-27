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
        if not isinstance(record, dict) or not isinstance(record.get("question"), str):
            raise ValueError(f"Line {line_number} must contain a question string")
        records.append(record)
    return records
