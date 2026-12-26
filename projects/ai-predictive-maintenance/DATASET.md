# CWRU Bearing Dataset: acquisition and processing

## Source

Use original Case Western Reserve University (CWRU) Bearing Data Center files:

- Official download index: https://engineering.case.edu/bearingdatacenter/download-data-file
- Normal baseline recordings: https://engineering.case.edu/bearingdatacenter/normal-baseline-data
- 48 kHz drive-end fault recordings: https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data

CWRU documents normal bearings and seeded single-point defects. Its recordings include drive-end and fan-end vibration and motor RPM. Drive-end recordings are available at 12 kHz and 48 kHz, depending on experiment. Consult the source pages for test conditions and sampling rates.

## Download a balanced starting set

Download at least two independent recordings per class from the official pages, for example:

- Normal: Normal_0.mat, Normal_1.mat
- Inner race: IR007_0.mat, IR007_1.mat
- Ball: B007_0.mat, B007_1.mat
- Outer race: OR007@6_0.mat, OR007@6_1.mat

These names follow the labels in the CWRU tables. Use the 48 kHz drive-end fault page for fault files and the 48 kHz normal baseline files so all recordings in this example use a common sampling rate. If necessary, rename copies using Normal, IR, B or OR prefixes. Keep original file IDs in your notes. Do not mix 12 kHz and 48 kHz files under one sampling-rate setting.

Put files in data/raw/cwru/. Raw MAT files are excluded from Git; do not commit the original data.

## Extract features

For 48 kHz files:

    motor-maint prepare-cwru --input data/raw/cwru --output data/processed/cwru_features.csv --sample-rate 48000

For 12 kHz recordings, use --sample-rate 12000 and store the output separately.

The pipeline extracts overlapping 2,048-sample drive-end vibration windows with 50% overlap. Features include RMS, standard deviation, peak-to-peak amplitude, skewness, kurtosis, crest factor, spectral centroid, dominant frequency and spectral bandwidth.

## Evaluation

Windows from one recording are correlated. Do not randomly split windows from the same recording across train and test sets. The dashboard uses StratifiedGroupKFold with source_file as the group so complete recordings are held out. For stronger research, hold out operating loads, defect diameters or entire experimental conditions.

## Provenance and limitations

Cite the original CWRU Bearing Data Center when using the data. The dataset contains controlled laboratory experiments with seeded defects on a test motor. It is not equivalent to naturally developing faults in production plants. Report exact file IDs, sampling rates, windowing settings, split strategy and class balance.
