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

The script downloads 40 original MAT files from the official CWRU file host and saves them under data/raw/cwru/ with descriptive local names. The selection contains four normal baseline recordings and, for each of the three fault types, three seeded fault diameters (0.007, 0.014 and 0.021 inches) at four motor loads (0, 1, 2 and 3 HP). It prints each file's size and SHA-256 checksum. Existing files are kept unless you pass --force.

The downloader's complete numeric-ID mapping follows. The local filename records fault type, diameter and motor load; the numeric ID is the original CWRU file name.

| Original IDs | Local filenames | Condition |
| --- | --- | --- |
| 97–100 | Normal_0.mat … Normal_3.mat | Healthy, loads 0–3 HP |
| 109–112 | IR007_0.mat … IR007_3.mat | Inner race, 0.007 in, loads 0–3 HP |
| 122–125 | B007_0.mat … B007_3.mat | Ball, 0.007 in, loads 0–3 HP |
| 135–138 | OR007@6_0.mat … OR007@6_3.mat | Outer race centred at 6:00, 0.007 in, loads 0–3 HP |
| 174–177 | IR014_0.mat … IR014_3.mat | Inner race, 0.014 in, loads 0–3 HP |
| 189–192 | B014_0.mat … B014_3.mat | Ball, 0.014 in, loads 0–3 HP |
| 201–204 | OR014@6_0.mat … OR014@6_3.mat | Outer race centred at 6:00, 0.014 in, loads 0–3 HP |
| 213, 214, 215, 217 | IR021_0.mat … IR021_3.mat | Inner race, 0.021 in, loads 0–3 HP |
| 226–229 | B021_0.mat … B021_3.mat | Ball, 0.021 in, loads 0–3 HP |
| 238–241 | OR021@6_0.mat … OR021@6_3.mat | Outer race centred at 6:00, 0.021 in, loads 0–3 HP |

The numeric IDs are taken from the linked official CWRU tables. For the 0.021-inch inner-race recordings, the official table links the four load conditions to 213, 214, 215 and 217 respectively; do not assume numeric IDs are always contiguous.
Raw MAT files are excluded from Git; do not commit the original data.

## Manual download

Alternatively, download the same files from the official source pages and rename them according to the table above. Keep a note of original IDs and source conditions.

## Extract features

The selected sample recordings are intended for the 48 kHz drive-end workflow:

    motor-maint prepare-cwru --input data/raw/cwru --output data/processed/cwru_features.csv --sample-rate 48000

Do not mix 12 kHz and 48 kHz recordings in one processing run. This curated selection is intended for the 48 kHz drive-end workflow. If you independently add 12 kHz recordings, process them separately with --sample-rate 12000 and write to a separate output CSV.

The pipeline extracts overlapping 2,048-sample drive-end vibration windows with 50% overlap. Features include RMS, standard deviation, peak-to-peak amplitude, skewness, kurtosis, crest factor, spectral centroid, dominant frequency and spectral bandwidth.

## Evaluation

Windows from one recording are correlated. Do not randomly split windows from the same recording across train and test sets. The dashboard uses StratifiedGroupKFold with source_file as the group so complete recordings are held out. For stronger research, hold out operating loads, defect diameters or entire experimental conditions.

The expanded selection contains four healthy recordings and twelve recordings for each seeded fault class, giving four independent source recordings per class and enabling four-fold grouped cross-validation. It spans three fault diameters and four loads, but the class counts are still unequal and all recordings come from one laboratory test rig. Treat scores as exploratory. For a stronger test, perform leave-one-load-out or leave-one-diameter-out evaluation and report the exact files and split configuration; do not present a single score as evidence of industrial readiness.

## Provenance and limitations

Cite the original CWRU Bearing Data Center when using the data. The dataset contains controlled laboratory experiments with seeded defects on a test motor. It is not equivalent to naturally developing faults in production plants. Report exact file IDs, sampling rates, windowing settings, split strategy and class balance.
