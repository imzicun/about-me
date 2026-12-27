# CWRU Bearing Dataset: acquisition and processing

## Source

Use original Case Western Reserve University (CWRU) Bearing Data Center files:

- Official download index: https://engineering.case.edu/bearingdatacenter/download-data-file
- Normal baseline recordings: https://engineering.case.edu/bearingdatacenter/normal-baseline-data
- 48 kHz drive-end fault recordings: https://engineering.case.edu/bearingdatacenter/48k-drive-end-bearing-fault-data

CWRU documents normal bearings and seeded single-point defects. Its recordings include drive-end and fan-end vibration and motor RPM. Drive-end recordings are available at 12 kHz and 48 kHz, depending on experiment. Consult the source pages for test conditions and sampling rates.

## Automated download (recommended)

From the project root, run:

    python scripts/download_cwru.py

The script downloads eight original MAT files from the official CWRU file host and saves them under data/raw/cwru/ with descriptive local names. It prints each file's size and SHA-256 checksum. Existing files are kept unless you pass --force.

The mapping used by the script is:

| Original CWRU file | Local filename | Label |
| --- | --- | --- |
| 97.mat | Normal_0.mat | healthy |
| 98.mat | Normal_1.mat | healthy |
| 109.mat | IR007_0.mat | inner_race |
| 110.mat | IR007_1.mat | inner_race |
| 122.mat | B007_0.mat | ball |
| 123.mat | B007_1.mat | ball |
| 135.mat | OR007@6_0.mat | outer_race |
| 136.mat | OR007@6_1.mat | outer_race |

These are original numeric file IDs; local filenames are only aliases used by this project's label parser. Verify the source tables if you change the selected records or operating loads.

Raw MAT files are excluded from Git; do not commit the original data.

## Manual download

Alternatively, download the same files from the official source pages and rename them according to the table above. Keep a note of original IDs and source conditions.

## Extract features

The selected sample recordings are intended for the 48 kHz drive-end workflow:

    motor-maint prepare-cwru --input data/raw/cwru --output data/processed/cwru_features.csv --sample-rate 48000

Do not mix 12 kHz and 48 kHz recordings in one processing run. If you use a 12 kHz group, process it separately with --sample-rate 12000 and write to a separate output CSV.

The pipeline extracts overlapping 2,048-sample drive-end vibration windows with 50% overlap. Features include RMS, standard deviation, peak-to-peak amplitude, skewness, kurtosis, crest factor, spectral centroid, dominant frequency and spectral bandwidth.

## Evaluation

Windows from one recording are correlated. Do not randomly split windows from the same recording across train and test sets. The dashboard uses StratifiedGroupKFold with source_file as the group so complete recordings are held out. For stronger research, hold out operating loads, defect diameters or entire experimental conditions.

With only two recordings per class, group-aware cross-validation is a small-sample demonstration, not a definitive benchmark. Report the exact files and split configuration, and avoid presenting a single score as evidence of industrial readiness.

## Provenance and limitations

Cite the original CWRU Bearing Data Center when using the data. The dataset contains controlled laboratory experiments with seeded defects on a test motor. It is not equivalent to naturally developing faults in production plants. Report exact file IDs, sampling rates, windowing settings, split strategy and class balance.
