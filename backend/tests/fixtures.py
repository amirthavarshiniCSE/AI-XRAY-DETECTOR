"""Builds tiny UNTRAINED models for plumbing tests only. Their output is medically meaningless.

Never copy these into ml/model_files.
"""
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

LABELS = ["Atelectasis", "Cardiomegaly", "Pneumothorax"]


def write_model_dir(path: Path, *, nested=True, task="multilabel", logits=False, resize_mode="stretch",
                    backend="tensorflow", color_mode="rgb", base_pooling=None, densenet=False) -> Path:
    import keras
    from keras import layers

    keras.utils.set_random_seed(7)
    path.mkdir(parents=True, exist_ok=True)
    channels = 3 if color_mode == "rgb" else 1
    labels = LABELS[:2] if task == "binary" else LABELS
    units = 1 if task == "binary" else len(labels)
    activation = None if logits else ("softmax" if task == "multiclass" else "sigmoid")
    size = 64

    inputs = keras.Input((size, size, channels))
    if densenet:
        base = keras.applications.DenseNet121(include_top=False, weights=None, input_shape=(size, size, 3))
        base.trainable = False
        x = base(inputs)
    elif nested:
        inner = keras.Input((size, size, channels))
        y = layers.Conv2D(8, 3, strides=2, padding="same", activation="relu", name="conv_a")(inner)
        y = layers.Conv2D(16, 3, strides=2, padding="same", activation="relu", name="conv_last")(y)
        if base_pooling:
            y = layers.GlobalAveragePooling2D()(y)
        x = keras.Model(inner, y, name="backbone")(inputs)
    else:
        x = layers.Conv2D(8, 3, strides=2, padding="same", activation="relu", name="conv_a")(inputs)
        x = layers.Conv2D(16, 3, strides=2, padding="same", activation="relu", name="conv_last")(x)
    if not base_pooling:
        x = layers.GlobalAveragePooling2D()(x)
    outputs = layers.Dense(units, activation=activation)(x)
    keras.Model(inputs, outputs).save(path / "chest_xray_model.keras")

    files = {
        "class_labels.json": labels,
        "preprocessing_config.json": {
            "image_size": [size, size], "color_mode": color_mode, "resize_backend": backend,
            "resize_mode": resize_mode, "interpolation": "bilinear",
            "normalization": {"type": "rescale", "scale": 1 / 255},
        },
        "model_metadata.json": {
            "model_name": "UNTRAINED TEST FIXTURE", "model_version": "test-0", "task_type": task,
            "outputs_are_logits": logits, "thresholds": 0.5,
        },
    }
    for name, content in files.items():
        (path / name).write_text(json.dumps(content))
    return path


def xray_bytes(width=300, height=260, fmt="PNG") -> bytes:
    """A synthetic grayscale gradient with blobs. Not a real radiograph."""
    yy, xx = np.mgrid[0:height, 0:width]
    image = 40 + 80 * xx / width
    for cx, cy, r in [(0.3, 0.45, 0.18), (0.7, 0.55, 0.12)]:
        image += 100 * np.exp(-(((xx - cx * width) ** 2 + (yy - cy * height) ** 2) / (r * width) ** 2))
    buffer = io.BytesIO()
    Image.fromarray(np.clip(image, 0, 255).astype(np.uint8)).save(buffer, fmt)
    return buffer.getvalue()
