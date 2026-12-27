"""Leakage-aware model comparison for grouped bearing-vibration data."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from motor_maintenance.bearing import FEATURE_COLUMNS


def build_models(random_state: int = 42) -> dict[str, Any]:
    """Return the three candidate estimators with preprocessing in each pipeline."""
    return {
        "Random Forest": make_pipeline(
            StandardScaler(),
            RandomForestClassifier(
                n_estimators=300,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=random_state,
                n_jobs=-1,
            ),
        ),
        "Support Vector Machine": make_pipeline(
            StandardScaler(),
            SVC(C=2.0, kernel="rbf", class_weight="balanced"),
        ),
        "Histogram Gradient Boosting": make_pipeline(
            StandardScaler(),
            HistGradientBoostingClassifier(
                max_iter=150,
                learning_rate=0.08,
                l2_regularization=1.0,
                random_state=random_state,
            ),
        ),
    }


def grouped_model_comparison(
    data: pd.DataFrame, n_splits: int | None = None, random_state: int = 42
) -> dict[str, Any]:
    """Generate out-of-fold predictions with entire source recordings held out.

    Metrics are pooled over out-of-fold windows. Windows are not independent
    experimental units; report the small number of source recordings alongside
    every metric and treat these estimates as exploratory.
    """
    required = set(FEATURE_COLUMNS + ["fault", "source_file"])
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    frame = data.dropna(subset=list(required)).copy()
    if frame.empty:
        raise ValueError("No complete feature rows are available.")

    X = frame[FEATURE_COLUMNS].astype(float)
    y = frame["fault"].astype(str)
    groups = frame["source_file"].astype(str)
    classes = sorted(y.unique())
    recordings_per_class = frame.groupby("fault")["source_file"].nunique()
    minimum_groups = int(recordings_per_class.min())
    if minimum_groups < 2:
        raise ValueError("At least two independent source recordings per class are required.")
    folds = min(n_splits or minimum_groups, minimum_groups)
    if folds < 2:
        raise ValueError("Grouped evaluation requires at least two folds.")

    splitter = StratifiedGroupKFold(
        n_splits=folds, shuffle=True, random_state=random_state
    )
    split_indices = list(splitter.split(X, y, groups))
    for fold_number, (train_idx, test_idx) in enumerate(split_indices, start=1):
        train_groups = set(groups.iloc[train_idx])
        test_groups = set(groups.iloc[test_idx])
        if train_groups.intersection(test_groups):
            raise RuntimeError(f"Recording leakage detected in fold {fold_number}.")
        if set(y.iloc[train_idx]) != set(classes) or set(y.iloc[test_idx]) != set(classes):
            raise ValueError(
                "A grouped fold does not contain every class in both partitions. "
                "Add more independent recordings per class."
            )

    predictions: dict[str, np.ndarray] = {
        name: np.empty(len(frame), dtype=object) for name in build_models()
    }
    fold_rows: list[dict[str, Any]] = []
    shap_model = None
    shap_background = None
    shap_explain = None

    for fold_number, (train_idx, test_idx) in enumerate(split_indices, start=1):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
        for name, estimator in build_models(random_state + fold_number).items():
            estimator.fit(X_train, y_train)
            fold_prediction = estimator.predict(X_test)
            predictions[name][test_idx] = fold_prediction
            fold_rows.append({
                "model": name,
                "fold": fold_number,
                "accuracy": accuracy_score(y_test, fold_prediction),
                "balanced_accuracy": balanced_accuracy_score(y_test, fold_prediction),
                "macro_f1": f1_score(
                    y_test, fold_prediction, labels=classes, average="macro",
                    zero_division=0,
                ),
                "held_out_recordings": groups.iloc[test_idx].nunique(),
            })
            if name == "Random Forest" and fold_number == 1:
                shap_model = estimator[-1]
                shap_background = X_train.copy()
                shap_explain = X_test.copy()

    summary_rows = []
    reports = {}
    matrices = {}
    for name, predicted in predictions.items():
        actual = y.to_numpy()
        summary_rows.append({
            "model": name,
            "accuracy": accuracy_score(actual, predicted),
            "balanced_accuracy": balanced_accuracy_score(actual, predicted),
            "macro_f1": f1_score(
                actual, predicted, labels=classes, average="macro", zero_division=0
            ),
        })
        reports[name] = classification_report(
            actual, predicted, labels=classes, output_dict=True, zero_division=0
        )
        matrices[name] = confusion_matrix(actual, predicted, labels=classes)

    return {
        "summary": pd.DataFrame(summary_rows).sort_values("macro_f1", ascending=False),
        "fold_metrics": pd.DataFrame(fold_rows),
        "reports": reports,
        "confusion_matrices": matrices,
        "predictions": predictions,
        "actual": y.to_numpy(),
        "classes": classes,
        "source_recordings": int(groups.nunique()),
        "folds": folds,
        "shap_model": shap_model,
        "shap_background": shap_background,
        "shap_explain": shap_explain,
    }
