import csv
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class CsvProfile:
    """Compact, deterministic profile of a tabular engineering dataset."""

    row_count: int
    columns: tuple[str, ...]
    numeric_columns: dict[str, dict[str, float | int]]
    missing_values: dict[str, int]


def inspect_csv(path: Path, *, max_rows: int = 100_000) -> CsvProfile:
    """Read and profile a UTF-8 CSV without executing or retaining uploaded content."""
    if max_rows < 1:
        raise ValueError("max_rows must be at least 1")

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            header = next(reader, None)
            if header:
                for row_number, row in enumerate(reader, start=2):
                    if row and len(row) != len(header):
                        raise ValueError(
                            f"CSV parse error on row {row_number}: "
                            "field count does not match the header"
                        )
    except UnicodeDecodeError as exc:
        raise ValueError("CSV files must use UTF-8 encoding") from exc
    except OSError as exc:
        raise ValueError("Could not read CSV file") from exc

    if not header or not any(name.strip() for name in header):
        raise ValueError("CSV file is empty or has no header")
    if any(not name.strip() for name in header):
        raise ValueError("CSV column names must not be blank")
    if len(set(header)) != len(header):
        raise ValueError("CSV contains duplicate column names")

    try:
        frame = pd.read_csv(
            path,
            encoding="utf-8-sig",
            on_bad_lines="error",
            nrows=max_rows + 1,
        )
    except UnicodeDecodeError as exc:
        raise ValueError("CSV files must use UTF-8 encoding") from exc
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        raise ValueError("CSV parse error: check that every row matches the header") from exc
    except OSError as exc:
        raise ValueError("Could not read CSV file") from exc

    if len(frame) > max_rows:
        raise ValueError(f"CSV exceeds the configured row limit of {max_rows}")
    if frame.empty:
        raise ValueError("CSV contains a header but no data rows")

    missing_values = {str(column): int(frame[column].isna().sum()) for column in frame.columns}
    numeric_columns: dict[str, dict[str, float | int]] = {}

    for column in frame.columns:
        values = frame[column]
        converted = pd.to_numeric(values, errors="coerce")
        non_missing_count = int(values.notna().sum())
        if non_missing_count == 0 or int(converted.notna().sum()) != non_missing_count:
            continue

        numeric = converted.dropna()
        numeric_columns[str(column)] = {
            "count": int(numeric.size),
            "mean": float(numeric.mean()),
            "median": float(numeric.median()),
            "standard_deviation": float(numeric.std(ddof=1)) if numeric.size > 1 else 0.0,
            "minimum": float(numeric.min()),
            "maximum": float(numeric.max()),
        }

    return CsvProfile(
        row_count=int(len(frame)),
        columns=tuple(str(column) for column in frame.columns),
        numeric_columns=numeric_columns,
        missing_values=missing_values,
    )
