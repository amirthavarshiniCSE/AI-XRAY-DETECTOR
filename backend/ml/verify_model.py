"""Check an exported model without starting the web app.

    python -m ml.verify_model path/to/xray.png [--model-dir ml/model_files]

Compare the printed probabilities with Colab's for the same image. They should agree closely.
"""
import argparse
import logging
from pathlib import Path

from .inference import load_model_service


def main() -> None:
    logging.basicConfig()
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    parser.add_argument("--model-dir", type=Path, default=Path(__file__).parent / "model_files")
    args = parser.parse_args()
    service = load_model_service(args.model_dir)
    print(service.status_message)
    if not service.ready:
        raise SystemExit(1)
    result = service.analyze(args.image.read_bytes())
    for score in result.scores:
        print(f"  {score['label']:<24} {score['probability']:.6f}")
    print("Findings:", [f["label"] for f in result.findings] or "none above threshold")
    print("Grad-CAM:", result.gradcam)


if __name__ == "__main__":
    main()
