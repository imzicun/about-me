import numpy as np
import pytest

from engimind.tools.signal import analyse_signal


def test_fft_detects_dominant_frequency():
    sample_rate = 1000.0
    time = np.arange(1000) / sample_rate
    signal = np.sin(2 * np.pi * 50 * time)
    result = analyse_signal(signal.tolist(), sample_rate)
    assert result.outputs["dominant_frequency_hz"] == pytest.approx(50.0, abs=1.0)


def test_fft_rejects_non_finite_samples():
    with pytest.raises(ValueError):
        analyse_signal([0.0, float("nan"), 1.0], 100.0)


def test_fft_rejects_oversized_sample_arrays():
    with pytest.raises(ValueError, match="limited to"):
        analyse_signal([0.0] * 100_001, 100.0)
