import math

import numpy as np

from engimind.schemas.chat import ToolResult

MAX_SIGNAL_SAMPLES = 100_000


def analyse_signal(samples: list[float], sample_rate_hz: float) -> ToolResult:
    if len(samples) > MAX_SIGNAL_SAMPLES:
        raise ValueError(f"Signal analysis is limited to {MAX_SIGNAL_SAMPLES} samples")
    values = np.asarray(samples, dtype=float)
    if values.ndim != 1 or values.size < 4:
        raise ValueError("At least four one-dimensional samples are required")
    if not math.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive")
    if not np.isfinite(values).all():
        raise ValueError("Signal samples must all be finite")
    centred = values - np.mean(values)
    windowed = centred * np.hanning(values.size)
    spectrum = np.abs(np.fft.rfft(windowed))
    frequencies = np.fft.rfftfreq(values.size, d=1.0 / sample_rate_hz)
    if spectrum.size <= 1 or np.max(spectrum[1:]) == 0:
        dominant = 0.0
    else:
        dominant = float(frequencies[1 + int(np.argmax(spectrum[1:]))])
    rms = float(np.sqrt(np.mean(np.square(values))))
    return ToolResult(
        tool_name="signal_analysis",
        inputs={"sample_count": int(values.size), "sample_rate_hz": sample_rate_hz},
        outputs={
            "rms": rms,
            "mean": float(np.mean(values)),
            "peak_to_peak": float(np.ptp(values)),
            "dominant_frequency_hz": dominant,
            "frequency_resolution_hz": sample_rate_hz / values.size,
        },
        assumptions=[
            "Uniform sampling",
            "Hann window applied before FFT",
            "DC component excluded from dominant frequency",
        ],
        units={"sample_rate_hz": "Hz", "dominant_frequency_hz": "Hz", "rms": "input units"},
    )
