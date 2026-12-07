"""Paste into a Google Colab cell AFTER training. Writes the four files the web app needs.

EDIT every value below so it matches how you actually trained the model.
Then unzip model_export.zip into backend/ml/model_files/.
"""
import json
import shutil
from pathlib import Path

# `model` is your trained keras model from earlier cells.
LABELS = ["Atelectasis", "Cardiomegaly"]  # EDIT: exact output order of the model

PREPROCESSING = {
    "image_size": [224, 224],        # [height, width]
    "color_mode": "rgb",             # "rgb" | "grayscale"
    "resize_backend": "tensorflow",  # library used in training: "tensorflow" | "pillow" | "opencv"
    "resize_mode": "stretch",        # "stretch" | "pad" | "center_crop"
    "interpolation": "bilinear",     # "bilinear" | "bicubic" | "nearest" | "area" | "lanczos"
    "antialias": False,
    # Choose ONE, matching training:
    #   {"type": "rescale", "scale": 1 / 255}
    #   {"type": "imagenet"}              <- keras.applications.densenet.preprocess_input
    #   {"type": "standardize", "scale": 1 / 255, "mean": [..], "std": [..]}
    #   {"type": "per_image"}
    #   {"type": "none"}                  <- normalisation is already a layer inside the model
    "normalization": {"type": "imagenet"},
}

METADATA = {
    "model_name": "DenseNet121 chest X-ray",
    "model_version": "1.0.0",
    "task_type": "multilabel",    # "multilabel" | "multiclass" | "binary"
    "outputs_are_logits": False,  # True if the last layer has no sigmoid/softmax
    "thresholds": 0.5,            # number, or {"Atelectasis": 0.31, ...} chosen on validation data
    "normal_label": None,         # e.g. "No Finding" or "Normal" if it is one of LABELS
    "gradcam_layer": None,        # leave None to auto-detect the last feature map
}

out = Path("model_export")
out.mkdir(exist_ok=True)
model.save(out / "chest_xray_model.keras")  # noqa: F821  (defined in your notebook)
for name, content in [("class_labels.json", LABELS),
                      ("preprocessing_config.json", PREPROCESSING),
                      ("model_metadata.json", METADATA)]:
    (out / name).write_text(json.dumps(content, indent=2))
shutil.make_archive("model_export", "zip", out)

import keras, tensorflow as tf  # noqa: E402,E401
print("Saved model_export.zip. TensorFlow", tf.__version__, "Keras", keras.__version__)
print("Install these same versions in the backend if loading fails.")
