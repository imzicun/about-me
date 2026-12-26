"""Command-line interface: pdm train / pdm predict."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .data import make_dataset
from .model import load_bundle, predict, save_bundle, train


def main() -> None:
    parser = argparse.ArgumentParser(description="AI predictive maintenance toolkit")
    sub = parser.add_subparsers(dest="command", required=True)

    train_parser = sub.add_parser(
        "train", help="generate telemetry, train models and save artefacts"
    )
    train_parser.add_argument("--samples", type=int, default=12_000)
    train_parser.add_argument("--output", default="artifacts")

    predict_parser = sub.add_parser("predict", help="score a CSV of motor telemetry")
    predict_parser.add_argument("input")
    predict_parser.add_argument("--model", default="artifacts/model.joblib")
    predict_parser.add_argument("--output", default="artifacts/predictions.csv")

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

    telemetry = pd.read_csv(args.input)
    scored = predict(load_bundle(args.model), telemetry)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scored.to_csv(output_path, index=False)
    print(scored[
        ["predicted_fault", "prediction_confidence", "risk_score", "risk_band"]
    ].head().to_string(index=False))
    print(f"Saved predictions to {output_path}")


if __name__ == "__main__":
    main()
