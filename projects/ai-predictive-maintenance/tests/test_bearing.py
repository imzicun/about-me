import numpy as np
import pytest
from motor_maintenance.bearing import extract_window_features, label_from_filename

def test_filename_label_mapping():
    assert label_from_filename("Normal_0.mat") == "healthy"
    assert label_from_filename("IR007_1.mat") == "inner_race"
    assert label_from_filename("B007_0.mat") == "ball"
    assert label_from_filename("OR007@6_0.mat") == "outer_race"
    assert label_from_filename("IR014_3.mat") == "inner_race"
    assert label_from_filename("B021_2.mat") == "ball"
    assert label_from_filename("OR021@6_3.mat") == "outer_race"
    assert label_from_filename("Normal_3.mat") == "healthy"

def test_unknown_filename_is_rejected():
    with pytest.raises(ValueError, match="Cannot infer"):
        label_from_filename("unknown.mat")

def test_signal_features_are_finite():
    rng = np.random.default_rng(4)
    features = extract_window_features(rng.normal(size=2048),12000)
    assert len(features) == 9
    assert all(np.isfinite(value) for value in features.values())

def test_short_signal_is_rejected():
    with pytest.raises(ValueError, match="at least 16"):
        extract_window_features(np.ones(10),12000)
