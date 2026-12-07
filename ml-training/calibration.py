"""Platt scaling: maps raw scores to frequencies observed on the validation set.

A weighted loss deliberately inflates raw scores, so "0.8" does not mean an 80% chance.
Calibration corrects this FOR THIS DATASET ONLY. It is not clinical calibration: another hospital,
scanner or population needs its own validation.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression

MIN_POSITIVES = 20


def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def fit(targets: np.ndarray, scores: np.ndarray, labels: list[str]) -> dict:
    """Returns {label: {"a": slope, "b": intercept} or None when there is too little data."""
    result = {}
    for i, label in enumerate(labels):
        truth = targets[:, i]
        if truth.sum() < MIN_POSITIVES or (len(truth) - truth.sum()) < MIN_POSITIVES:
            result[label] = None
            continue
        model = LogisticRegression(C=1e6).fit(_logit(scores[:, i]).reshape(-1, 1), truth)
        result[label] = {"a": float(model.coef_[0, 0]), "b": float(model.intercept_[0])}
    return result


def apply(score: float, parameters: dict | None) -> float | None:
    if not parameters:
        return None
    return float(1 / (1 + np.exp(-(parameters["a"] * _logit(score) + parameters["b"]))))
