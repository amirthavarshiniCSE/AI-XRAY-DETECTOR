"""Pixel value normalisation."""
import numpy as np


def _normalize(x: np.ndarray, norm: dict) -> np.ndarray:
    kind = norm["type"]
    if kind == "rescale":
        return x * float(norm["scale"]) + float(norm.get("offset", 0.0))
    if kind == "imagenet":
        return (x / 255.0 - np.array([0.485, 0.456, 0.406])) / np.array([0.229, 0.224, 0.225])
    if kind == "standardize":
        return (x * float(norm["scale"]) - np.array(norm["mean"])) / np.array(norm["std"])
    if kind == "per_image":
        return (x - x.mean()) / max(float(x.std()), 1e-7)
    return x
