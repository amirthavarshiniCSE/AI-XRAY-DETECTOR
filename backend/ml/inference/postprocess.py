"""Raw model outputs to probabilities and findings."""
import numpy as np

from ..config import ModelConfig
from .types import InferenceError


def to_probabilities(raw: np.ndarray, config: ModelConfig) -> np.ndarray:
    if config.outputs_are_logits:
        if config.task_type == "multiclass":
            e = np.exp(raw - raw.max())
            raw = e / e.sum()
        else:
            raw = 1 / (1 + np.exp(-np.clip(raw, -60, 60)))
    if not np.all(np.isfinite(raw)) or raw.min() < 0 or raw.max() > 1:
        raise InferenceError('Model outputs are not probabilities; check "outputs_are_logits".')
    if config.task_type == "multiclass" and abs(float(raw.sum()) - 1) > 1e-3:
        raise InferenceError("Multiclass outputs do not sum to 1; check the task type.")
    return np.array([1 - raw[0], raw[0]]) if config.task_type == "binary" else raw


def select_findings(probs: np.ndarray, config: ModelConfig) -> tuple[list[dict], list[dict], dict]:
    """Returns (all scores, positive findings, the category Grad-CAM should explain by default)."""
    scores = [{"label": label, "probability": float(p), "threshold": config.thresholds.get(label)}
              for label, p in zip(config.labels, probs)]
    abnormal = [s for s in scores if s["label"] != config.normal_label]
    if config.task_type == "multiclass":
        best = max(scores, key=lambda s: s["probability"])
        findings = [] if best["label"] == config.normal_label else [best]
    else:
        findings = [s for s in abnormal if s["probability"] >= s["threshold"]]
    findings.sort(key=lambda s: s["probability"], reverse=True)
    target = (findings or sorted(abnormal, key=lambda s: s["probability"], reverse=True))[0]
    return scores, findings, target
