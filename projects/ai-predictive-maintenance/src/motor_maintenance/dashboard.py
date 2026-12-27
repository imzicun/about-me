"""Streamlit dashboard for CWRU bearing vibration diagnosis."""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from motor_maintenance.bearing import FEATURE_COLUMNS
from motor_maintenance.evaluation import grouped_model_comparison

st.set_page_config(page_title="Bearing Health Monitor", page_icon="⚙️", layout="wide")
st.title("⚙️ Industrial Bearing Health Monitor")
st.caption("CWRU vibration benchmark · signal processing · machine-learning fault diagnosis")
st.warning(
    "Educational research dashboard only. This model is not validated for plant "
    "maintenance or safety decisions."
)

with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload extracted CWRU feature CSV", type=["csv"])
default_path = Path("data/processed/cwru_features.csv")
if uploaded is not None:
    data = pd.read_csv(uploaded)
elif default_path.exists():
    data = pd.read_csv(default_path)
else:
    st.info(
        "No feature dataset found. Download CWRU MAT files, run motor-maint "
        "prepare-cwru, then refresh."
    )
    st.markdown(
        "[Official CWRU Bearing Data Center]"
        "(https://engineering.case.edu/bearingdatacenter/download-data-file)"
    )
    st.stop()

required = set(FEATURE_COLUMNS + ["fault", "source_file"])
missing = required - set(data.columns)
if missing:
    st.error("CSV missing columns: " + ", ".join(sorted(missing)))
    st.stop()
data = data.dropna(subset=list(required)).copy()
for column in FEATURE_COLUMNS:
    data[column] = pd.to_numeric(data[column], errors="coerce")
data = data.dropna(subset=FEATURE_COLUMNS)
if data.empty:
    st.error("No valid feature rows found.")
    st.stop()

classes = sorted(data.fault.astype(str).unique())
files_per_class = data.groupby("fault").source_file.nunique()
a, b, c, d = st.columns(4)
a.metric("Vibration windows", f"{len(data):,}")
b.metric("Source recordings", f"{data.source_file.nunique():,}")
c.metric("Fault classes", len(classes))
d.metric("Window size", "2,048 samples")

st.subheader("Dataset overview")
left, right = st.columns(2)
with left:
    counts = data.groupby("fault").size().rename("windows").reset_index()
    st.plotly_chart(
        px.bar(counts, x="fault", y="windows", title="Windows per class"),
        use_container_width=True,
    )
with right:
    sample = data.sample(min(len(data), 5000), random_state=42)
    st.plotly_chart(
        px.box(sample, x="fault", y="rms", color="fault", title="Vibration RMS by fault"),
        use_container_width=True,
    )

st.subheader("Grouped model comparison")
st.write(
    "Every fold holds out complete source recordings. The table reports pooled "
    "out-of-fold window metrics; overlapping windows are correlated, so the "
    "recording count—not the window count—is the key limitation."
)
if files_per_class.min() < 2:
    st.error("At least two independent MAT recordings per fault class are required.")
    st.stop()

if st.button("Run grouped model comparison", type="primary"):
    with st.spinner("Training three models across grouped recording splits..."):
        try:
            result = grouped_model_comparison(data)
            st.session_state["bearing_v2_result"] = result
        except Exception as exc:
            st.error(f"Evaluation could not be completed: {exc}")

result = st.session_state.get("bearing_v2_result")
if result is not None:
    st.success(
        f"Completed {result['folds']}-fold grouped evaluation across "
        f"{result['source_recordings']} independent recordings."
    )
    class_recordings = files_per_class.sort_index()
    recording_summary = ", ".join(
        f"{fault}: {count}" for fault, count in class_recordings.items()
    )
    st.info(
        f"Independent source recordings per class: {recording_summary}. "
        "Metrics pool out-of-fold windows; overlapping windows are correlated, "
        "so the independent recording count—not the window count—is the key "
        "limitation. Results are exploratory and may be sensitive to the "
        "recordings and operating conditions represented in this dataset."
    )

    summary = result["summary"].copy()
    summary_display = summary.rename(columns={
        "model": "Model",
        "accuracy": "Accuracy",
        "balanced_accuracy": "Balanced accuracy",
        "macro_f1": "Macro F1",
    })
    st.markdown("#### Model leaderboard")
    st.dataframe(
        summary_display.style.format({
            "Accuracy": "{:.1%}",
            "Balanced accuracy": "{:.1%}",
            "Macro F1": "{:.3f}",
        }),
        use_container_width=True,
        hide_index=True,
    )
    st.plotly_chart(
        px.bar(
            summary.melt(
                id_vars="model",
                value_vars=["accuracy", "balanced_accuracy", "macro_f1"],
                var_name="metric",
                value_name="score",
            ),
            x="model",
            y="score",
            color="metric",
            barmode="group",
            title="Out-of-fold model comparison",
        ),
        use_container_width=True,
    )

    fold_metrics = result["fold_metrics"]
    st.markdown("#### Results by fold")
    st.dataframe(
        fold_metrics.style.format({
            "accuracy": "{:.1%}",
            "balanced_accuracy": "{:.1%}",
            "macro_f1": "{:.3f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    selected_model = st.selectbox("Inspect model", summary["model"].tolist())
    matrix = pd.DataFrame(
        result["confusion_matrices"][selected_model],
        index=result["classes"],
        columns=result["classes"],
    )
    st.plotly_chart(
        px.imshow(
            matrix,
            text_auto=True,
            aspect="auto",
            labels={"x": "Predicted", "y": "Actual", "color": "Windows"},
            title=f"{selected_model} — out-of-fold confusion matrix",
        ),
        use_container_width=True,
    )

    report = result["reports"][selected_model]
    class_rows = []
    for label in result["classes"]:
        class_rows.append({
            "Fault class": label,
            "Precision": report[label]["precision"],
            "Recall": report[label]["recall"],
            "F1": report[label]["f1-score"],
            "Support (windows)": int(report[label]["support"]),
        })
    st.markdown("#### Per-class performance")
    st.dataframe(
        pd.DataFrame(class_rows).style.format({
            "Precision": "{:.3f}", "Recall": "{:.3f}", "F1": "{:.3f}"
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("#### SHAP explanation — Random Forest")
    st.caption(
        "SHAP explains the Random Forest fitted on the first training fold, "
        "using that fold's held-out windows. It explains this model's outputs; "
        "it does not establish causality or improve the validation score."
    )
    try:
        import shap

        model = result["shap_model"]
        explain_data = result["shap_explain"].iloc[:150]
        scaled_explain_data = model[:-1].transform(explain_data)
        explainer = shap.TreeExplainer(model[-1])
        shap_values = explainer.shap_values(scaled_explain_data)
        if isinstance(shap_values, list):
            importance_values = sum(
                np.abs(values).mean(axis=0) for values in shap_values
            ) / len(shap_values)
        else:
            values = np.asarray(shap_values)
            if values.ndim == 3:
                importance_values = np.abs(values).mean(axis=(0, 2))
            else:
                importance_values = np.abs(values).mean(axis=0)
        shap_summary = pd.DataFrame({
            "feature": FEATURE_COLUMNS,
            "mean_absolute_shap": importance_values,
        }).sort_values("mean_absolute_shap", ascending=True)
        st.plotly_chart(
            px.bar(
                shap_summary,
                x="mean_absolute_shap",
                y="feature",
                orientation="h",
                title="Mean absolute SHAP value (first-fold held-out sample)",
            ),
            use_container_width=True,
        )
    except ImportError:
        st.warning(
            "SHAP is not installed in this environment. Install the explainability "
            "extra with: python -m pip install -e '.[dashboard,dev,explainability]'"
        )
    except Exception as exc:
        st.warning(f"SHAP explanation was unavailable for this run: {exc}")

st.subheader("Explore vibration windows")
chosen = st.selectbox("Fault class", classes)
subset = data[data.fault.astype(str) == chosen]
st.dataframe(
    subset[["source_file", "window_index", *FEATURE_COLUMNS]].head(100),
    use_container_width=True,
    hide_index=True,
)
