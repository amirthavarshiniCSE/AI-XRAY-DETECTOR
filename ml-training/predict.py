"""Reusable single-image prediction.

    python predict.py --model-dir outputs/densenet121 --image xray.png

From Python:
    predictor = Predictor("outputs/densenet121")
    result = predictor.predict("xray.png", gradcam_path="gradcam.png")
"""
import argparse
import json
from pathlib import Path

import keras
import numpy as np

import calibration
import config
import gradcam
from preprocessing import load_image

NOTICE = ("Experimental screening aid. These are potential findings that require radiologist review; "
          "this is not a diagnosis.")


class Predictor:
    """Loads the model once, then predicts any number of images."""

    def __init__(self, model_dir):
        folder = Path(model_dir)
        required = ("model.keras", "class_labels.json", "model_metadata.json", "preprocessing_config.json")
        missing = [name for name in required if not (folder / name).is_file()]
        if missing:
            raise FileNotFoundError(f"{folder} is missing {missing}. Run train.py and evaluate.py first.")
        self.architecture = folder.name
        if self.architecture not in config.ARCHITECTURES:
            raise ValueError("The model folder must be named 'cnn' or 'densenet121'.")
        self.model = keras.saving.load_model(folder / "model.keras", compile=False)
        self.labels = json.loads((folder / "class_labels.json").read_text())
        self.thresholds = json.loads((folder / "model_metadata.json").read_text())["thresholds"]
        calibration_file = folder / "calibration.json"
        self.calibrators = json.loads(calibration_file.read_text()) if calibration_file.is_file() else {}

    def predict(self, image_path, gradcam_path=None) -> dict:
        batch = load_image(image_path, self.architecture)
        scores = np.asarray(self.model(batch, training=False))[0]
        results = [{
            "label": label,
            "model_probability": float(score),
            "validation_calibrated_probability": calibration.apply(float(score), self.calibrators.get(label)),
            "threshold": float(self.thresholds[label]),
            "flagged": bool(score >= self.thresholds[label]),
        } for label, score in zip(self.labels, scores)]
        results.sort(key=lambda r: r["model_probability"], reverse=True)
        found = [r["label"] for r in results if r["flagged"]]
        output = {
            "assessment": "Potential abnormality flagged" if found else "No finding above threshold",
            "potential_findings": found,
            "scores": results,
            "confidence_note": ("model_probability is an uncalibrated model score. The calibrated value reflects "
                                "frequencies in the validation data only and is NOT clinically calibrated."),
            "notice": NOTICE,
        }
        if gradcam_path:
            label = found[0] if found else results[0]["label"]
            gradcam.explain(self.model, image_path, self.architecture, label, gradcam_path)
            output["gradcam"] = {"label": label, "file": str(gradcam_path)}
        return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict one chest X-ray.")
    parser.add_argument("--model-dir", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--gradcam-out", default="gradcam.png")
    args = parser.parse_args()
    print(json.dumps(Predictor(args.model_dir).predict(args.image, args.gradcam_out), indent=2))


if __name__ == "__main__":
    main()
