"""Copies a trained, evaluated model into the four files the web application expects.

    python export_for_app.py --model-dir outputs/densenet121 --out model_export
Then copy the files into backend/ml/model_files/ and restart the backend.
"""
import argparse
import shutil
from pathlib import Path

FILES = {
    "model.keras": "chest_xray_model.keras",
    "class_labels.json": "class_labels.json",
    "preprocessing_config.json": "preprocessing_config.json",
    "model_metadata.json": "model_metadata.json",
}


def export(model_dir, out) -> Path:
    source, target = Path(model_dir), Path(out)
    missing = [name for name in FILES if not (source / name).is_file()]
    if missing:
        raise FileNotFoundError(f"{source} is missing {missing}. Run train.py and then evaluate.py.")
    target.mkdir(parents=True, exist_ok=True)
    for name, new_name in FILES.items():
        shutil.copy2(source / name, target / new_name)
    shutil.make_archive(str(target), "zip", target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export a model for the web app.")
    parser.add_argument("--model-dir", required=True)
    parser.add_argument("--out", default="model_export")
    args = parser.parse_args()
    print(f"Exported to {export(args.model_dir, args.out)} (and a .zip beside it)")
