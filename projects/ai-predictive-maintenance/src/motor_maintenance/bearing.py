"""CWRU bearing dataset ingestion and signal-window feature extraction."""
from __future__ import annotations
import re
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.stats import kurtosis, skew

LABEL_PATTERNS = [
    (re.compile(r"^(normal|n)(?:_|$)", re.I), "healthy"),
    (re.compile(r"^(ir|inner)[0-9]*(?:_|$)", re.I), "inner_race"),
    (re.compile(r"^(b|ball)[0-9]*(?:_|$)", re.I), "ball"),
    (re.compile(r"^(or|outer)[0-9@]*(?:_|$)", re.I), "outer_race"),
]
FEATURE_COLUMNS = ["rms", "standard_deviation", "peak_to_peak", "skewness", "kurtosis",
                   "crest_factor", "spectral_centroid_hz", "dominant_frequency_hz",
                   "spectral_bandwidth_hz"]

def label_from_filename(filename: str) -> str:
    stem = Path(filename).stem
    for pattern, label in LABEL_PATTERNS:
        if pattern.search(stem):
            return label
    raise ValueError(f"Cannot infer bearing label from {filename!r}; use Normal, IR, B or OR prefix.")

def extract_window_features(signal: np.ndarray, sample_rate_hz: int) -> dict[str, float]:
    x = np.asarray(signal, dtype=float).ravel()
    if x.size < 16 or not np.isfinite(x).all():
        raise ValueError("Signal window must contain at least 16 finite samples")
    x = x - np.mean(x)
    rms = float(np.sqrt(np.mean(x**2)))
    spectrum = np.abs(np.fft.rfft(x))
    frequencies = np.fft.rfftfreq(x.size, d=1.0 / sample_rate_hz)
    spectrum[0] = 0.0
    total = float(spectrum.sum()) + 1e-12
    centroid = float(np.sum(frequencies * spectrum) / total)
    bandwidth = float(np.sqrt(np.sum(((frequencies-centroid)**2)*spectrum)/total))
    peak_idx = int(np.argmax(spectrum))
    return {
        "rms": rms, "standard_deviation": float(np.std(x)),
        "peak_to_peak": float(np.ptp(x)),
        "skewness": float(skew(x, bias=False)),
        "kurtosis": float(kurtosis(x, fisher=True, bias=False)),
        "crest_factor": float(np.max(np.abs(x))/(rms+1e-12)),
        "spectral_centroid_hz": centroid,
        "dominant_frequency_hz": float(frequencies[peak_idx]),
        "spectral_bandwidth_hz": bandwidth,
    }

def process_mat_file(path: str | Path, sample_rate_hz: int = 12000,
                     window_size: int = 2048, overlap: float = 0.5) -> pd.DataFrame:
    path = Path(path)
    if not 0 <= overlap < 1:
        raise ValueError("overlap must be in [0, 1)")
    if window_size < 16:
        raise ValueError("window_size must be at least 16")
    mat = loadmat(path)
    candidates = [(k, v) for k, v in mat.items()
                  if not k.startswith("__") and k.upper().endswith("DE_TIME")]
    if not candidates:
        raise ValueError(f"No drive-end variable ending in DE_time found in {path.name}")
    signal = np.asarray(candidates[0][1], dtype=float).ravel()
    step = max(1, int(window_size*(1-overlap)))
    label = label_from_filename(path.name)
    rpm_arrays = [np.asarray(v, dtype=float).ravel() for k, v in mat.items()
                  if not k.startswith("__") and k.upper().endswith("RPM")]
    rpm = float(np.nanmean(rpm_arrays[0])) if rpm_arrays and rpm_arrays[0].size else np.nan
    rows = []
    for index, start in enumerate(range(0, signal.size-window_size+1, step)):
        row = extract_window_features(signal[start:start+window_size], sample_rate_hz)
        row.update({"fault": label, "source_file": path.name, "window_index": index,
                    "rpm": rpm, "sample_rate_hz": sample_rate_hz})
        rows.append(row)
    if not rows:
        raise ValueError(f"{path.name} is shorter than the requested window")
    return pd.DataFrame(rows)

def process_directory(directory: str | Path, sample_rate_hz: int = 12000,
                      window_size: int = 2048, overlap: float = 0.5) -> pd.DataFrame:
    files = sorted(Path(directory).glob("*.mat"))
    if not files:
        raise FileNotFoundError(f"No .mat files found in {directory}")
    return pd.concat([process_mat_file(p, sample_rate_hz, window_size, overlap)
                      for p in files], ignore_index=True)
