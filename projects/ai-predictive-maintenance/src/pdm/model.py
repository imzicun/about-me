"""Training, evaluation, inference and model persistence."""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .data import FEATURES


def train(frame: pd.DataFrame, random_state: int = 42) -> tuple[dict, dict]:
    """Train fault classification and healthy-baseline anomaly models."""
    missing = {"fault", *FEATURES} - set(frame.columns)
    if missing:
        raise ValueError(f"Training data is missing columns: {', '.join(sorted(missing))}")
    if frame["fault"].nunique() < 2:
        raise ValueError("Training data must contain at least two fault classes")

    X, y = frame[FEATURES], frame["fault"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=random_state, stratify=y
    )
    classifier = Pipeline([
        ("scale", StandardScaler()),
        ("model", RandomForestClassifier(
            n_estimators=350,
            max_depth=16,
            min_samples_leaf=2,
            class_weight="balanced_subsample",
            random_state=random_state,
            n_jobs=-1,
        )),
    ])
    classifier.fit(X_train, y_train)
    predictions = classifier.predict(X_test)

    healthy = X_train.loc[y_train == "healthy"]
    anomaly = Pipeline([
        ("scale", StandardScaler()),
        ("model", IsolationForest(
            n_estimators=250,
            contamination=0.08,
            random_state=random_state,
            n_jobs=-1,
        )),
    ])
    anomaly.fit(healthy)

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "macro_f1": float(f1_score(y_test, predictions, average="macro")),
        "report": classification_report(
            y_test, predictions, output_dict=True, zero_division=0
        ),
        "confusion_matrix": confusion_matrix(
            y_test, predictions, labels=classifier.classes_
        ).tolist(),
        "classes": classifier.classes_.tolist(),
        "feature_importance": dict(zip(
            FEATURES,
            classifier.named_steps["model"].feature_importances_.tolist(),
        )),
        "test_size": int(len(y_test)),
    }
    bundle = {"classifier": classifier, "anomaly_detector": anomaly, "features": FEATURES}
    return bundle, metrics


def save_bundle(bundle: dict, path: str | Path) -> None:
    """Persist a trained model bundle."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path)


def load_bundle(path: str | Path) -> dict:
    """Load a previously saved model bundle. Only load trusted files."""
    return joblib.load(path)


def predict(bundle: dict, telemetry: pd.DataFrame) -> pd.DataFrame:
    """Return predicted fault, confidence, anomaly flag and transparent risk band."""
    missing = set(bundle["features"]) - set(telemetry.columns)
    if missing:
        raise ValueError(f"Missing telemetry columns: {', '.join(sorted(missing))}")

    X = telemetry[bundle["features"]]
    if X.empty:
        raise ValueError("Telemetry input must contain at least one row")
    if not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError("Telemetry features must contain only finite numeric values")

    classifier = bundle["classifier"]
    probabilities = classifier.predict_proba(X)
    labels = classifier.predict(X)
    confidence = probabilities.max(axis=1)
    anomaly_flag = bundle["anomaly_detector"].predict(X) == -1
    healthy_index = list(classifier.classes_).index("healthy")
    fault_probability = 1.0 - probabilities[:, healthy_index]
    risk_score = np.clip(
        0.75 * fault_probability + 0.25 * anomaly_flag.astype(float), 0, 1
    )
    risk_band = np.select(
        [risk_score >= 0.75, risk_score >= 0.4],
        ["HIGH", "MEDIUM"],
        default="LOW",
    )

    result = telemetry.copy()
    result["predicted_fault"] = labels
    result["prediction_confidence"] = confidence.round(4)
    result["anomaly_detected"] = anomaly_flag
    result["risk_score"] = risk_score.round(4)
    result["risk_band"] = risk_band
    return result
