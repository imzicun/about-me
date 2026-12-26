import pandas as pd
import pytest

from motor_maintenance.data import FEATURES, make_dataset
from motor_maintenance.model import predict, train


def test_generator_is_reproducible_and_valid():
    first = make_dataset(500, 7)
    second = make_dataset(500, 7)
    pd.testing.assert_frame_equal(first, second)
    assert set(first.fault.unique()) == {
        "healthy", "bearing_wear", "overheating", "misalignment", "electrical_fault"
    }
    assert all(first[column].notna().all() for column in FEATURES)


def test_training_and_prediction_contract():
    frame = make_dataset(1_200, 3)
    bundle, metrics = train(frame)
    scored = predict(bundle, frame[FEATURES].head(20))
    assert len(scored) == 20
    assert scored.risk_score.between(0, 1).all()
    assert set(scored.risk_band).issubset({"LOW", "MEDIUM", "HIGH"})
    assert 0 <= metrics["macro_f1"] <= 1


def test_missing_features_raise_clear_error():
    bundle, _ = train(make_dataset(500, 2))
    with pytest.raises(ValueError, match="Missing telemetry columns"):
        predict(bundle, pd.DataFrame({"temperature_c": [40]}))


def test_invalid_training_input_is_rejected():
    with pytest.raises(ValueError, match="at least 100"):
        make_dataset(99)


def test_non_finite_inference_input_is_rejected():
    bundle, _ = train(make_dataset(500, 2))
    bad_input = pd.DataFrame([{column: 1.0 for column in FEATURES}])
    bad_input.loc[0, "rpm"] = float("nan")
    with pytest.raises(ValueError, match="finite numeric"):
        predict(bundle, bad_input)
