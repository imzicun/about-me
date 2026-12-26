"""Streamlit dashboard for CWRU bearing vibration diagnosis."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from motor_maintenance.bearing import FEATURE_COLUMNS

st.set_page_config(page_title="Bearing Health Monitor", page_icon="⚙️", layout="wide")
st.title("⚙️ Industrial Bearing Health Monitor")
st.caption("CWRU vibration benchmark · signal processing · machine-learning fault diagnosis")
st.warning("Educational research dashboard only. This model is not validated for plant maintenance or safety decisions.")

with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload extracted CWRU feature CSV", type=["csv"])
default_path = Path("data/processed/cwru_features.csv")
if uploaded is not None:
    data = pd.read_csv(uploaded)
elif default_path.exists():
    data = pd.read_csv(default_path)
else:
    st.info("No feature dataset found. Download CWRU MAT files, run motor-maint prepare-cwru, then refresh.")
    st.markdown("[Official CWRU Bearing Data Center](https://engineering.case.edu/bearingdatacenter/download-data-file)")
    st.stop()

required = set(FEATURE_COLUMNS + ["fault", "source_file"])
missing = required - set(data.columns)
if missing:
    st.error("CSV missing columns: " + ", ".join(sorted(missing)))
    st.stop()
data = data.dropna(subset=FEATURE_COLUMNS+["fault", "source_file"]).copy()
for col in FEATURE_COLUMNS:
    data[col] = pd.to_numeric(data[col], errors="coerce")
data = data.dropna(subset=FEATURE_COLUMNS)
if data.empty:
    st.error("No valid feature rows found.")
    st.stop()

classes = sorted(data.fault.astype(str).unique())
files_per_class = data.groupby("fault").source_file.nunique()
a,b,c,d = st.columns(4)
a.metric("Vibration windows", f"{len(data):,}")
b.metric("Source recordings", f"{data.source_file.nunique():,}")
c.metric("Fault classes", len(classes))
d.metric("Window size", "2,048 samples")
st.subheader("Dataset overview")
left,right = st.columns(2)
with left:
    counts = data.groupby("fault").size().rename("windows").reset_index()
    st.plotly_chart(px.bar(counts, x="fault", y="windows", title="Windows per class"), use_container_width=True)
with right:
    sample = data.sample(min(len(data),5000), random_state=42)
    st.plotly_chart(px.box(sample, x="fault", y="rms", color="fault", title="Vibration RMS by fault"), use_container_width=True)

st.subheader("Train and evaluate")
st.write("Evaluation holds out complete source recordings, rather than randomly splitting overlapping windows, to reduce near-duplicate leakage.")
if files_per_class.min() < 2:
    st.error("At least two independent MAT recordings per fault class are required.")
    st.stop()
if st.button("Train model and evaluate held-out recordings", type="primary"):
    X = data[FEATURE_COLUMNS].astype(float)
    y = data.fault.astype(str)
    groups = data.source_file.astype(str)
    splitter = StratifiedGroupKFold(n_splits=min(4,int(files_per_class.min())), shuffle=True, random_state=42)
    selected = None
    for train_idx,test_idx in splitter.split(X,y,groups):
        if set(y.iloc[train_idx]) == set(classes) and set(y.iloc[test_idx]) == set(classes):
            selected = (train_idx,test_idx)
            break
    if selected is None:
        st.error("Could not form a grouped split containing every class in both partitions. Add more recordings per class.")
        st.stop()
    train_idx,test_idx = selected
    model = make_pipeline(StandardScaler(), RandomForestClassifier(
        n_estimators=300, min_samples_leaf=2, class_weight="balanced",
        random_state=42, n_jobs=-1))
    model.fit(X.iloc[train_idx],y.iloc[train_idx])
    predicted = model.predict(X.iloc[test_idx])
    actual = y.iloc[test_idx]
    m1,m2,m3 = st.columns(3)
    m1.metric("Held-out accuracy",f"{accuracy_score(actual,predicted):.1%}")
    m2.metric("Held-out macro F1",f"{f1_score(actual,predicted,average='macro'):.3f}")
    m3.metric("Held-out recordings",groups.iloc[test_idx].nunique())
    cm = pd.DataFrame(confusion_matrix(actual,predicted,labels=classes),index=classes,columns=classes)
    st.plotly_chart(px.imshow(cm,text_auto=True,aspect="auto",
        labels={"x":"Predicted","y":"Actual","color":"Windows"},
        title="Confusion matrix — held-out recordings"),use_container_width=True)
    importance = pd.Series(model[-1].feature_importances_,index=FEATURE_COLUMNS).sort_values().reset_index()
    importance.columns = ["feature","importance"]
    st.plotly_chart(px.bar(importance,x="importance",y="feature",orientation="h",
        title="Random Forest feature importance"),use_container_width=True)
    st.success("Evaluation complete. These metrics apply only to this dataset and split.")

st.subheader("Explore vibration windows")
chosen = st.selectbox("Fault class",classes)
subset = data[data.fault.astype(str)==chosen]
st.dataframe(subset[["source_file","window_index",*FEATURE_COLUMNS]].head(100),
             use_container_width=True,hide_index=True)
