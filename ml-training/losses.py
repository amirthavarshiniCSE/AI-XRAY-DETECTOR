"""Handling class imbalance.

Most images have none of a given finding (Hernia appears in well under 1%). With a plain loss the
model can score well by always answering "no". These losses make missed positives cost more.
"""
import keras
import numpy as np


def positive_weights(targets: np.ndarray, cap: float = 20.0) -> np.ndarray:
    """negatives / positives per label, computed from TRAINING labels only, capped for stability."""
    positives = targets.sum(axis=0)
    negatives = len(targets) - positives
    return np.clip(negatives / np.maximum(positives, 1), 1.0, cap).astype(np.float32)


def weighted_bce(weights):
    weights = [float(w) for w in weights]

    def loss(y_true, y_pred):
        ops = keras.ops
        y_pred = ops.clip(y_pred, 1e-7, 1 - 1e-7)
        w = ops.convert_to_tensor(weights, dtype="float32")
        return -ops.mean(w * y_true * ops.log(y_pred) + (1 - y_true) * ops.log(1 - y_pred), axis=-1)

    return loss


def build_loss(name: str, targets: np.ndarray):
    if name == "weighted_bce":
        return weighted_bce(positive_weights(targets))
    if name == "focal":
        return keras.losses.BinaryFocalCrossentropy(apply_class_balancing=True, alpha=0.75, gamma=2.0)
    if name == "bce":
        return "binary_crossentropy"
    raise ValueError(f"Unknown loss: {name!r}")
