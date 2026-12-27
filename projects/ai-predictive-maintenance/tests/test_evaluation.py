import numpy as np
import pandas as pd
import pytest

from motor_maintenance.bearing import FEATURE_COLUMNS
from motor_maintenance.evaluation import grouped_model_comparison


def make_grouped_fixture():
    rng = np.random.default_rng(12)
    rows = []
    centers = {"healthy": 0.0, "ball": 1.0, "inner_race": 2.0, "outer_race": 3.0}
    for label, center in centers.items():
        for recording in range(2):
            for _ in range(24):
                values = rng.normal(center, 0.25, len(FEATURE_COLUMNS))
                row = dict(zip(FEATURE_COLUMNS, values))
                row.update(fault=label, source_file=f"{label}_{recording}.mat")
                rows.append(row)
    return pd.DataFrame(rows)


def test_grouped_comparison_returns_all_models_and_metrics():
    result = grouped_model_comparison(make_grouped_fixture(), n_splits=2)
    assert set(result["summary"].model) == {
        "Random Forest", "Support Vector Machine", "Histogram Gradient Boosting"
    }
    assert result["folds"] == 2
    assert result["source_recordings"] == 8
    assert set(result["classes"]) == {"healthy", "ball", "inner_race", "outer_race"}
    assert all(matrix.shape == (4, 4) for matrix in result["confusion_matrices"].values())


def test_grouped_comparison_rejects_single_recording_per_class():
    frame = make_grouped_fixture()
    frame = frame[frame.source_file.str.endswith("_0.mat")]
    with pytest.raises(ValueError, match="two independent"):
        grouped_model_comparison(frame)
