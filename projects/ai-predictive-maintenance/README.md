# AI Predictive Maintenance for Industrial Motors and Bearings

An end-to-end Python portfolio project exploring condition monitoring through synthetic motor telemetry and the real, publicly available Case Western Reserve University (CWRU) bearing vibration benchmark.

> **Important:** This is an educational research project, not a validated industrial diagnostic product. CWRU recordings are controlled laboratory experiments with seeded defects. Never use these predictions to make real maintenance or safety decisions.

## Project capabilities

### Synthetic motor demonstration
- Generates temperature, vibration, current, rotational speed, load and acoustic-noise telemetry.
- Trains a Random Forest classifier for five simulated operating states.
- Fits an Isolation Forest using healthy training observations.
- Provides a transparent heuristic risk score and command-line inference.

### CWRU bearing workflow
- Reads original CWRU MATLAB (.mat) recordings.
- Extracts overlapping windows from the drive-end vibration channel.
- Calculates RMS, standard deviation, peak-to-peak amplitude, skewness, kurtosis, crest factor and frequency-domain features.
- Preserves source recording IDs for group-aware evaluation.
- Provides a Streamlit dashboard with class distribution, feature exploration, confusion matrix and feature importance.
- Holds out complete recordings with StratifiedGroupKFold to reduce leakage between overlapping windows.

## Quick start

Python 3.10 or later is required.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

pip install -e ".[dashboard,dev]"
pytest
```

## Run the synthetic demonstration

```bash
motor-maint train --samples 12000
```

## Use the real CWRU bearing dataset

1. Follow [DATASET.md](DATASET.md) to download original MAT files from the [official CWRU Bearing Data Center](https://engineering.case.edu/bearingdatacenter/download-data-file).
2. Put the files in data/raw/cwru/. Do not commit raw data to Git.
3. Ensure files processed together use the correct common sampling rate. The 48 kHz drive-end fault recordings and normal baseline recordings provide a consistent starting point. Consult the source record details and do not silently mix rates. Consult the source record details and do not silently mix rates.

For a 12 kHz group:

```bash
motor-maint prepare-cwru --input data/raw/cwru --output data/processed/cwru_features.csv --sample-rate 48000
```

For 12 kHz files, use --sample-rate 12000 and write to a separate output CSV.

## Launch the dashboard

```bash
streamlit run src/motor_maintenance/dashboard.py
```

The dashboard reads data/processed/cwru_features.csv by default. Alternatively, upload a generated feature CSV in the sidebar. Press "Train model and evaluate held-out recordings" to train and evaluate the bearing classifier.

At least two independent source recordings per fault class are required. For a meaningful evaluation, use multiple files per class and report the exact record IDs, sampling rate, window size, overlap and split configuration.

## Evaluation methodology

Overlapping windows from the same raw recording are strongly correlated. Randomly splitting individual windows can produce optimistic results because near-duplicate signal segments may appear in both training and test data. The dashboard groups by source_file and uses StratifiedGroupKFold to hold out entire recordings.

For stronger generalisation experiments, hold out operating loads, defect diameters or entire experimental conditions. The CWRU dataset is a controlled benchmark from one test rig; performance on it does not establish generalisation to other machines or naturally evolving field faults.

## Risk score in synthetic demo

The synthetic demo uses the transparent heuristic:

```text
risk = 0.75 × (1 − P(healthy)) + 0.25 × anomaly_flag
```

This is a prioritisation heuristic, not a calibrated probability of failure or remaining-useful-life estimate.

## Project structure

```text
src/motor_maintenance/data.py       Synthetic telemetry generator
src/motor_maintenance/model.py      Synthetic model training and inference
src/motor_maintenance/bearing.py    CWRU MAT ingestion and signal feature extraction
src/motor_maintenance/cli.py        Command-line interface
src/motor_maintenance/dashboard.py  Streamlit bearing-health dashboard
tests/                Automated tests
DATASET.md            Dataset acquisition and methodology
artifacts/            Local synthetic model outputs (not committed)
data/raw/             Downloaded MAT files (not committed)
data/processed/       Extracted feature CSVs (not committed)
```

## Roadmap

- [ ] Run the full pipeline against a downloaded CWRU subset and record reproducible metrics.
- [ ] Compare Random Forest with gradient boosting and simpler signal-threshold baselines.
- [ ] Evaluate transfer across load, defect size and fault location.
- [ ] Add SHAP explanations and model calibration.
- [ ] Add temporal drift monitoring and false-alarm analysis.
- [ ] Investigate a second independent bearing dataset for external validation.

## CV description

**AI Predictive Maintenance and Bearing Fault Diagnosis | Python, scikit-learn, SciPy, Streamlit**

- Built a Python pipeline to ingest bearing vibration recordings, segment signals into overlapping windows and extract time- and frequency-domain features.
- Developed a Random Forest fault-diagnosis workflow and interactive Streamlit dashboard for exploring bearing-condition data.
- Designed group-aware model evaluation that holds out complete source recordings to reduce leakage from correlated signal windows.
- Documented dataset provenance, preprocessing assumptions, model limitations and reproducible execution steps.

Only claim the CWRU workflow as evaluated after you have downloaded data, run the pipeline and inspected the results. Do not put performance figures on your CV until they have been reproduced and the evaluation setup is stated.

## Dataset citation

Case Western Reserve University, Bearing Data Center, "Download a Data File". https://engineering.case.edu/bearingdatacenter/download-data-file

## Licence

MIT for this project's original code. The CWRU recordings remain subject to the dataset provider's terms; consult the source before redistribution.
