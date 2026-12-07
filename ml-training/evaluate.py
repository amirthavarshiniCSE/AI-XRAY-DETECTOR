"""Evaluates a trained model on the held-out test patients.

    python evaluate.py --data-dir /content/nih --output-dir /content/outputs --arch densenet121

Thresholds and calibration come from the VALIDATION set; all reported numbers from the TEST set.
"""
import argparse
import json

import keras
import numpy as np
import pandas as pd

import calibration
import config
import metrics
from dataset_loader import load_metadata
from plots import plot_confusion_matrices, plot_roc
from preprocessing import make_dataset


def load_split(frame: pd.DataFrame, run, name: str) -> pd.DataFrame:
    """Re-creates the split saved during training, in the same order."""
    path = run / f"split_{name}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found. Train this architecture first.")
    saved = pd.read_csv(path)
    part = saved[["image"]].merge(frame, on="image", how="left")
    if part["path"].isna().any():
        raise FileNotFoundError(f"Some {name} images from training are missing from --data-dir.")
    return part


def predict_split(model, part, architecture, batch_size):
    scores = model.predict(make_dataset(part, architecture, batch_size), verbose=1)
    return part[config.LABELS].to_numpy(dtype=int), np.asarray(scores)


def evaluate(args) -> dict:
    run = config.run_dir(args.output_dir, args.arch)
    if not (run / "model.keras").is_file():
        raise FileNotFoundError(f"No trained model in {run}. Run train.py first.")
    model = keras.saving.load_model(run / "model.keras", compile=False)
    frame = load_metadata(args.data_dir)

    val_truth, val_scores = predict_split(model, load_split(frame, run, "validation"), args.arch, args.batch_size)
    thresholds = metrics.choose_thresholds(val_truth, val_scores, args.target_sensitivity)
    calibrators = calibration.fit(val_truth, val_scores, config.LABELS)

    truth, scores = predict_split(model, load_split(frame, run, "test"), args.arch, args.batch_size)
    rows = metrics.per_class(truth, scores, thresholds, config.LABELS)
    results = {
        "architecture": args.arch,
        "target_validation_sensitivity": args.target_sensitivity,
        "overall": metrics.overall(truth, scores, thresholds, rows),
        "per_class": rows,
    }
    (run / "evaluation_results.json").write_text(json.dumps(results, indent=2))
    (run / "calibration.json").write_text(json.dumps(calibrators, indent=2))
    (run / "model_metadata.json").write_text(json.dumps({
        "model_name": f"ChestX-ray14 {args.arch}",
        "model_version": args.model_version,
        "task_type": "multilabel",
        "outputs_are_logits": False,
        "thresholds": {label: float(t) for label, t in zip(config.LABELS, thresholds)},
        "normal_label": None,
        "gradcam_layer": None,
    }, indent=2))

    flat = pd.DataFrame([{**{k: v for k, v in r.items() if k != "confusion_matrix"}, **r["confusion_matrix"]}
                         for r in rows])
    flat.to_csv(run / "per_class_metrics.csv", index=False)
    plot_roc(truth, scores, config.LABELS, run / "roc_curves.png")
    plot_confusion_matrices(rows, run / "confusion_matrices.png")

    columns = ["label", "positives", "recall_sensitivity", "specificity", "precision", "f1", "roc_auc"]
    print(flat[columns].to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print(json.dumps(results["overall"], indent=2))
    print("Label accuracy is flattered by rare findings: compare it with the always-negative baseline.")
    return results


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Evaluate on the test set.")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--arch", choices=config.ARCHITECTURES, default="densenet121")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--target-sensitivity", type=float, default=0.8)
    parser.add_argument("--model-version", default="1.0.0")
    args = parser.parse_args(argv)
    if not 0 < args.target_sensitivity <= 1:
        parser.error("--target-sensitivity must be between 0 and 1")
    return args


if __name__ == "__main__":
    evaluate(parse_args())
