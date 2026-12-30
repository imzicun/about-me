# AI Predictive Maintenance for Industrial Motors and Bearings

![Dashboard overview, grouped model comparison, confusion matrix and SHAP explanation](https://raw.githubusercontent.com/imzicun/about-me/main/projects/ai-predictive-maintenance/assets/dashboard-showcase.jpg)

This is a Python project looking at how machine learning can help identify faults in industrial bearings. I started with a synthetic motor-data example, then built a workflow around vibration recordings from the Case Western Reserve University (CWRU) bearing dataset. The project covers signal processing, feature extraction, model comparison and a Streamlit dashboard for exploring the results.

> **Important:** This is an educational research project, not a validated industrial diagnostic product. CWRU recordings are controlled laboratory experiments with seeded defects. Never use these predictions to make real maintenance or safety decisions.

## What's included

### Synthetic motor demonstration
- Generates temperature, vibration, current, rotational speed, load and acoustic-noise telemetry.
- Trains a Random Forest classifier for five simulated operating states.
- Fits an Isolation Forest using healthy training observations.
- Provides a transparent heuristic risk score and command-line inference.

### CWRU bearing workflow
- Downloads a reproducible 40-recording subset of original CWRU MAT files spanning three fault diameters and four motor loads.
- Reads original CWRU MATLAB (.mat) recordings and extracts overlapping windows from the drive-end vibration channel.
- Calculates RMS, standard deviation, peak-to-peak amplitude, skewness, kurtosis, crest factor and frequency-domain features.
- Preserves source recording IDs for group-aware evaluation.
- Provides a Streamlit dashboard with class distribution, feature exploration, confusion matrix and feature importance.
- Holds out complete recordings with StratifiedGroupKFold to reduce leakage between overlapping windows.

## Quick start

Python 3.10 or later is required.

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS/Linux
source .venv/bin/activate

pip install -e ".[dashboard,dev,explainability]"
pytest
```

## Run the synthetic demonstration

```bash
motor-maint train --samples 12000
```

## Download and process the real CWRU dataset

From the project root:

```bash
python scripts/download_cwru.py
motor-maint prepare-cwru --input data/raw/cwru --output data/processed/cwru_features.csv --sample-rate 48000
```

The downloader retrieves 40 original MAT files from the official CWRU file host, stores them locally under data/raw/cwru/, and prints file sizes and SHA-256 checksums. The selection includes four healthy baseline recordings and inner-race, ball and centred outer-race faults at 0.007, 0.014 and 0.021 inches across 0–3 HP loads. It does not commit raw data to Git. See [DATASET.md](DATASET.md) for the original numeric file IDs, label mapping, source links and methodological limitations.

Do not mix 12 kHz and 48 kHz recordings in one processing run. If you choose 12 kHz files, use --sample-rate 12000 and write to a separate output CSV.

## Launch the dashboard

```bash
streamlit run src/motor_maintenance/dashboard.py
```

The dashboard reads data/processed/cwru_features.csv by default. Alternatively, upload a generated feature CSV in the sidebar. Press **Run grouped model comparison** to compare Random Forest, Support Vector Machine and Histogram Gradient Boosting with recording-level cross-validation. The dashboard reports pooled out-of-fold accuracy, balanced accuracy, macro F1, per-fold metrics, confusion matrices and per-class precision/recall/F1. It also provides a SHAP explanation for the Random Forest using held-out windows from the first fold.

The expanded subset contains four healthy recordings and twelve recordings per fault class, enabling four-fold grouped evaluation. It spans multiple seeded defect diameters and motor loads, but remains a small, controlled dataset from one test rig. Treat results as exploratory—not a robust estimate of deployment performance. The next validation step should hold out entire operating loads or defect diameters, and report exact record IDs, sampling rate, window size, overlap and split configuration.

## How I evaluated the models

Overlapping windows from the same raw recording are strongly correlated. Randomly splitting individual windows can produce optimistic results because near-duplicate signal segments may appear in both training and test data. The dashboard groups by source_file and uses StratifiedGroupKFold to hold out entire recordings in every fold. The three candidate algorithms are evaluated on the same folds. The headline metrics pool out-of-fold window predictions, while the fold table exposes split-to-split variation. The SHAP view explains the first-fold Random Forest fitted only on that fold’s training recordings; it is an explanation of model behaviour, not a causal analysis.

For stronger generalisation experiments, use leave-one-load-out and leave-one-diameter-out evaluation, holding out entire recordings from the selected condition. The CWRU dataset is a controlled benchmark from one test rig; performance on it does not establish generalisation to other machines or naturally evolving field faults.

## Results from the CWRU experiment

The 40-recording, 16,426-window dataset run produced the following four-fold, recording-grouped cross-validation results:

| Model | Accuracy | Balanced accuracy | Macro F1 |
|---|---:|---:|---:|
| Histogram Gradient Boosting | **82.5%** | **85.4%** | **0.858** |
| Random Forest | 81.7% | 84.7% | 0.851 |
| Support Vector Machine | 77.3% | 81.1% | 0.810 |

Histogram Gradient Boosting was the strongest model on the pooled out-of-fold metrics, although its advantage over Random Forest was modest.

For the displayed Histogram Gradient Boosting confusion matrix, the per-class results were:

| Fault class | Precision | Recall | F1 |
|---|---:|---:|---:|
| Ball | 0.676 | 0.845 | 0.751 |
| Healthy | 0.999 | 1.000 | 1.000 |
| Inner race | 0.956 | 0.826 | 0.886 |
| Outer race | 0.848 | 0.747 | 0.795 |

The main observed weakness was confusion between fault types: some inner-race and outer-race windows were predicted as ball faults, and some ball-fault windows were predicted as outer-race faults. Healthy windows were separated very effectively in this particular evaluation.

**Interpretation and limitations:** These are pooled out-of-fold window metrics, not 16,426 independent test cases. Windows overlap and are correlated; the grouping by source recording is intended to reduce leakage, but the number and diversity of independent recordings remain the important constraints. The CWRU recordings come from one controlled laboratory test rig, and these results do not establish performance on naturally developing faults or unseen industrial machines. Treat them as an exploratory benchmark, not a deployment claim. A stronger next experiment is leave-one-load-out and leave-one-defect-size-out validation, followed by external validation on a separate bearing dataset.

## Synthetic demo risk score

The synthetic demo uses the transparent heuristic:

```text
risk = 0.75 × (1 − P(healthy)) + 0.25 × anomaly_flag
```

This is a prioritisation heuristic, not a calibrated probability of failure or remaining-useful-life estimate.

## Project structure

```text
scripts/download_cwru.py             Reproducible original-data downloader
src/motor_maintenance/data.py       Synthetic telemetry generator
src/motor_maintenance/model.py      Synthetic model training and inference
src/motor_maintenance/bearing.py    CWRU MAT ingestion and signal feature extraction\nsrc/motor_maintenance/evaluation.py Grouped model comparison and metrics
src/motor_maintenance/cli.py        Command-line interface
src/motor_maintenance/dashboard.py  Streamlit bearing-health dashboard
tests/                              Automated tests
DATASET.md                          Dataset acquisition and methodology
artifacts/                           Local synthetic model outputs (not committed)
data/raw/                            Downloaded MAT files (not committed)
data/processed/                       Extracted feature CSVs (not committed)
```

## Roadmap

- [x] Run the full pipeline against the downloaded CWRU subset and record exploratory grouped-CV metrics.
- [x] Compare Random Forest, Support Vector Machine and Histogram Gradient Boosting.\n- [x] Add recording-level grouped cross-validation and per-class metrics.\n- [x] Add SHAP model explanations.\n- [ ] Expand the dataset to more independent recordings per class and evaluate across loads.
- [ ] Evaluate transfer across load, defect size and fault location.
- [ ] Add SHAP explanations and model calibration.
- [ ] Add temporal drift monitoring and false-alarm analysis.
- [ ] Investigate a second independent bearing dataset for external validation.

## CV description

**AI Predictive Maintenance and Bearing Fault Diagnosis | Python, scikit-learn, SciPy, Streamlit**

- Built a Python pipeline to ingest bearing vibration recordings, segment signals into overlapping windows and extract time- and frequency-domain features.
- Developed a Random Forest fault-diagnosis workflow and interactive Streamlit dashboard for exploring bearing-condition data.
- Designed four-fold group-aware cross-validation across 40 source recordings, holding out complete recordings to reduce leakage from correlated signal windows.
- Compared three classifiers, achieving 82.5% accuracy, 85.4% balanced accuracy and 0.858 macro F1 with Histogram Gradient Boosting on this CWRU benchmark.
- Documented dataset provenance, preprocessing assumptions, model limitations and reproducible execution steps.



## Dataset citation

Case Western Reserve University, Bearing Data Center, "Download a Data File". https://engineering.case.edu/bearingdatacenter/download-data-file

## Licence

MIT for this project's original code. The CWRU recordings remain subject to the dataset provider's terms; consult the source before redistribution.
