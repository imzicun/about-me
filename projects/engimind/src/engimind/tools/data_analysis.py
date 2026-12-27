import numpy as np

from engimind.schemas.chat import ToolResult

MAX_DATA_SAMPLES = 100_000


def describe_numeric_data(values: list[float]) -> ToolResult:
    if len(values) > MAX_DATA_SAMPLES:
        raise ValueError(f"Numeric data analysis is limited to {MAX_DATA_SAMPLES} values")
    data = np.asarray(values, dtype=float)
    if data.ndim != 1 or data.size == 0:
        raise ValueError("At least one numeric value is required")
    if not np.isfinite(data).all():
        raise ValueError("Values must all be finite")
    return ToolResult(
        tool_name="describe_numeric_data",
        inputs={"sample_count": int(data.size)},
        outputs={
            "mean": float(np.mean(data)),
            "median": float(np.median(data)),
            "standard_deviation": float(np.std(data, ddof=1)) if data.size > 1 else 0.0,
            "minimum": float(np.min(data)),
            "maximum": float(np.max(data)),
        },
        assumptions=[
            "Population standard deviation is not reported; "
            "sample standard deviation uses ddof=1"
        ],
        units={},
    )
