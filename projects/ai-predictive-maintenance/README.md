# AI Predictive Maintenance for Industrial Motors

An end-to-end machine-learning project for industrial motor condition monitoring. It generates simulated telemetry, trains a supervised fault classifier and a healthy-baseline anomaly detector, and produces an interpretable maintenance-priority score.

> **Safety and validity:** The included generator creates synthetic data. This repository is an educational portfolio project, not a validated diagnostic product. Do not use its outputs to make real maintenance or safety decisions.

## Capabilities

- Generates six-channel motor telemetry: temperature, vibration, current, rotational speed, load and acoustic noise.
- Classifies five states: healthy, bearing wear, overheating, misalignment and electrical fault.
- Fits an Isolation Forest using healthy training examples only.
- Combines classifier-derived fault likelihood and anomaly evidence into a transparent heuristic risk score.
- Reports accuracy, macro F1, per-class precision/recall, confusion matrix and feature importance.
- Provides a command-line interface for training and scoring CSV files.
- Includes automated tests for reproducibility, inference and invalid input handling.

## Quick start

Requires Python 3.10 or later.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -e ".[dev]"
pdm train --samples 12000
pytest
```

Training writes a model bundle, metrics JSON and generated telemetry to the `artifacts/` directory.

## Score new readings

Prepare a CSV containing these columns:

```text
temperature_c,vibration_mm_s,current_a,rpm,load_pct,noise_db
```

Then run:

```bash
pdm predict path/to/motor_readings.csv
```

The output includes `predicted_fault`, `prediction_confidence`, `anomaly_detected`, `risk_score` and `risk_band`.

## Architecture

```text
Synthetic telemetry
       |
       v
Feature validation and train/test split
       |
       +--------------------------+
       |                          |
       v                          v
Random Forest classifier    Isolation Forest
(supervised diagnosis)      (healthy baseline)
       |                          |
       +------------+-------------+
                    |
                    v
          Risk scoring and bands
                    |
                    v
        CSV predictions + metrics
```

## Model evaluation

The training pipeline uses a stratified holdout split and reports macro F1 alongside accuracy because the simulated classes are imbalanced. The anomaly detector is fitted only on healthy rows from the training partition to reduce label leakage.

Results depend on the random seed and sample count. The synthetic generator encodes simplified fault signatures, so high test scores do not demonstrate performance on real motors. In particular, random row splitting does not establish generalisation to unseen machines, sites or future operating periods.

## Risk score interpretation

The current demonstration uses:

```text
risk = 0.75 × (1 − P(healthy)) + 0.25 × anomaly_flag
```

The result is clipped to [0, 1] and grouped into LOW, MEDIUM and HIGH bands. This is a transparent prioritisation heuristic, not a calibrated failure probability or remaining-useful-life estimate.

## Project structure

```text
src/pdm/data.py       Synthetic telemetry generator
src/pdm/model.py      Training, evaluation, inference and persistence
src/pdm/cli.py        Command-line interface
tests/                Automated tests
artifacts/            Generated outputs (created locally; not committed)
```

## Roadmap

- [ ] Evaluate on a public bearing or motor dataset with documented provenance and licence.
- [ ] Use machine-level or time-based splits to test generalisation and reduce leakage.
- [ ] Compare Random Forest with gradient boosting and calibrated baselines.
- [ ] Add signal-window features such as RMS, kurtosis and crest factor.
- [ ] Add explainability with SHAP and a Streamlit monitoring dashboard.
- [ ] Track drift and quantify false-alarm rates under changing loads.

## CV description

**AI Predictive Maintenance System | Python, scikit-learn, pandas, NumPy**

- Developed an end-to-end machine-learning pipeline for industrial motor condition monitoring using multivariate temperature, vibration, current, speed and load telemetry.
- Implemented a Random Forest fault classifier and an Isolation Forest anomaly detector for five simulated operating states.
- Designed a transparent risk-scoring pipeline and evaluated performance using stratified holdout testing, macro F1 and per-class metrics.
- Packaged training and inference workflows as a reusable Python command-line tool with automated tests.

Only include measured performance figures on a CV after independently running the pipeline and clearly identifying the data as synthetic.

## Licence

MIT.
