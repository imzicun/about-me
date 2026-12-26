"""Command-line interface for synthetic and CWRU bearing workflows."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd
from .data import make_dataset
from .model import load_bundle, predict, save_bundle, train
from .bearing import process_directory

def main() -> None:
    parser = argparse.ArgumentParser(description="AI predictive maintenance toolkit")
    sub = parser.add_subparsers(dest="command", required=True)
    train_parser = sub.add_parser("train", help="train the synthetic demonstration models")
    train_parser.add_argument("--samples", type=int, default=12000)
    train_parser.add_argument("--output", default="artifacts")
    predict_parser = sub.add_parser("predict", help="score synthetic-format motor telemetry CSV")
    predict_parser.add_argument("input")
    predict_parser.add_argument("--model", default="artifacts/model.joblib")
    predict_parser.add_argument("--output", default="artifacts/predictions.csv")
    cwru_parser = sub.add_parser("prepare-cwru", help="extract features from original CWRU MAT files")
    cwru_parser.add_argument("--input", default="data/raw/cwru")
    cwru_parser.add_argument("--output", default="data/processed/cwru_features.csv")
    cwru_parser.add_argument("--sample-rate", type=int, default=48000)
    cwru_parser.add_argument("--window-size", type=int, default=2048)
    cwru_parser.add_argument("--overlap", type=float, default=0.5)
    args = parser.parse_args()

    if args.command == "train":
        output_dir = Path(args.output)
        frame = make_dataset(args.samples)
        bundle, metrics = train(frame)
        save_bundle(bundle, output_dir / "model.joblib")
        (output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
        frame.to_csv(output_dir / "synthetic_telemetry.csv", index=False)
        print(f"Model saved to {output_dir / 'model.joblib'}")
        print(f"Accuracy: {metrics['accuracy']:.3f} | Macro F1: {metrics['macro_f1']:.3f}")
        return

    if args.command == "prepare-cwru":
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        features = process_directory(args.input, args.sample_rate, args.window_size, args.overlap)
        features.to_csv(output_path, index=False)
        print(f"Extracted {len(features):,} windows from {features.source_file.nunique()} recordings")
        print(f"Class counts: {features.groupby('fault').size().to_dict()}")
        print(f"Saved features to {output_path}")
        return

    telemetry = pd.read_csv(args.input)
    scored = predict(load_bundle(args.model), telemetry)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scored.to_csv(output_path, index=False)
    print(scored[["predicted_fault", "prediction_confidence", "anomaly_detected", "risk_score", "risk_band"]].head().to_string(index=False))
    print(f"Saved predictions to {output_path}")

if __name__ == "__main__":
    main()
