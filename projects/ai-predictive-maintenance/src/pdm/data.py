"""Deterministic synthetic telemetry generator for motor condition monitoring."""
from __future__ import annotations

import numpy as np
import pandas as pd

FEATURES = ["temperature_c", "vibration_mm_s", "current_a", "rpm", "load_pct", "noise_db"]
FAULTS = ["healthy", "bearing_wear", "overheating", "misalignment", "electrical_fault"]


def make_dataset(n_samples: int = 12_000, random_state: int = 42) -> pd.DataFrame:
    """Generate labelled motor telemetry with overlapping, imperfect fault signatures.

    This is simulated data for a portfolio demonstration, not a substitute for
    validated industrial sensor data or a safety-critical diagnostic system.
    """
    if n_samples < 100:
        raise ValueError("n_samples must be at least 100")

    rng = np.random.default_rng(random_state)
    load = rng.uniform(20, 100, n_samples)
    rpm = rng.normal(1450, 35, n_samples) - 0.65 * (load - 60)
    fault = rng.choice(FAULTS, n_samples, p=[0.68, 0.12, 0.08, 0.07, 0.05])
    temp = 34 + 0.22 * load + rng.normal(0, 2.8, n_samples)
    vibration = 0.7 + 0.012 * load + rng.lognormal(-1.0, 0.35, n_samples)
    current = 1.8 + 0.055 * load + rng.normal(0, 0.22, n_samples)
    noise = 54 + 0.12 * load + rng.normal(0, 2.0, n_samples)

    masks = {name: fault == name for name in FAULTS if name != "healthy"}
    vibration[masks["bearing_wear"]] += rng.normal(
        2.2, 0.55, masks["bearing_wear"].sum()
    )
    temp[masks["bearing_wear"]] += rng.normal(4, 2, masks["bearing_wear"].sum())
    temp[masks["overheating"]] += rng.normal(
        23, 4, masks["overheating"].sum()
    )
    current[masks["overheating"]] += rng.normal(
        0.8, 0.3, masks["overheating"].sum()
    )
    vibration[masks["misalignment"]] += rng.normal(
        1.5, 0.4, masks["misalignment"].sum()
    )
    current[masks["misalignment"]] += rng.normal(
        0.55, 0.2, masks["misalignment"].sum()
    )
    rpm[masks["misalignment"]] -= rng.normal(
        35, 10, masks["misalignment"].sum()
    )
    current[masks["electrical_fault"]] += rng.normal(
        1.8, 0.45, masks["electrical_fault"].sum()
    )
    rpm[masks["electrical_fault"]] += rng.normal(
        -55, 18, masks["electrical_fault"].sum()
    )
    noise += np.maximum(vibration - 1.0, 0) * 2.5

    frame = pd.DataFrame({
        "temperature_c": temp,
        "vibration_mm_s": vibration,
        "current_a": current,
        "rpm": rpm,
        "load_pct": load,
        "noise_db": noise,
        "fault": fault,
    })
    return frame.sample(frac=1, random_state=random_state).reset_index(drop=True)
