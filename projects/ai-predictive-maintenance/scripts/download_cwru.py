"""Download a small, reproducible CWRU 48 kHz drive-end subset.

The original MAT files are downloaded from the official CWRU domain and are
kept outside version control. Run from the repository root:
    python scripts/download_cwru.py
"""
from __future__ import annotations

import argparse
import hashlib
import os
import urllib.error
import urllib.request
from pathlib import Path

FILES = {
    "97.mat": "Normal_0.mat",
    "98.mat": "Normal_1.mat",
    "109.mat": "IR007_0.mat",
    "110.mat": "IR007_1.mat",
    "122.mat": "B007_0.mat",
    "123.mat": "B007_1.mat",
    "135.mat": "OR007@6_0.mat",
    "136.mat": "OR007@6_1.mat",
}
BASE_URL = "https://engineering.case.edu/sites/default/files"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(original_name: str, destination: Path, force: bool) -> None:
    if destination.exists() and not force:
        print(f"Keeping existing file: {destination}")
        return

    url = f"{BASE_URL}/{original_name}"
    temporary = destination.with_suffix(destination.suffix + ".part")
    request = urllib.request.Request(
        url, headers={"User-Agent": "ai-predictive-maintenance-educational-project/1.0"}
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            content_type = response.headers.get("Content-Type", "")
            with temporary.open("wb") as output:
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(f"Could not download {url}: {exc}") from exc

    if not temporary.exists() or temporary.stat().st_size < 10_000:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(
            f"{url} did not return a plausible MAT file "
            f"(Content-Type: {content_type or 'unknown'})."
        )

    os.replace(temporary, destination)
    print(
        f"Downloaded {original_name} -> {destination.name} "
        f"({destination.stat().st_size:,} bytes, SHA-256 {sha256(destination)})"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path("data/raw/cwru"),
        help="Directory for downloaded MAT files (default: data/raw/cwru).",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Replace files that already exist in the output directory.",
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    print("Downloading the CWRU sample subset from the official data host.")
    print("Check DATASET.md for source IDs, labels, sampling-rate notes and limitations.")
    for original_name, local_name in FILES.items():
        download_file(original_name, args.output / local_name, args.force)

    print(f"\nFinished. {len(FILES)} named recordings are in: {args.output}")
    print("Next: motor-maint prepare-cwru --input data/raw/cwru "
          "--output data/processed/cwru_features.csv --sample-rate 48000")


if __name__ == "__main__":
    main()
