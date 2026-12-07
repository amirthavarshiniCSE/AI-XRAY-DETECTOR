"""Multi-label metrics and threshold selection."""
import numpy as np
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score, hamming_loss,
                             precision_recall_fscore_support, roc_auc_score)


def choose_thresholds(targets: np.ndarray, scores: np.ndarray, target_sensitivity: float = 0.8) -> np.ndarray:
    """Per label, the HIGHEST threshold that still catches `target_sensitivity` of positives.

    Chosen on the VALIDATION set only. Choosing it on the test set would flatter the results.
    A label with no validation positives keeps 0.5.
    """
    thresholds = np.full(targets.shape[1], 0.5)
    for i in range(targets.shape[1]):
        positives = np.sort(scores[targets[:, i] == 1, i])[::-1]
        if len(positives):
            needed = int(np.ceil(target_sensitivity * len(positives)))
            thresholds[i] = positives[max(needed, 1) - 1]
    return np.clip(thresholds, 1e-4, 1 - 1e-4)


def _auc(function, truth, score):
    """AUC is undefined when only one class is present; report null instead of inventing a value."""
    return float(function(truth, score)) if 0 < truth.sum() < len(truth) else None


def per_class(targets, scores, thresholds, labels) -> list[dict]:
    predicted = (scores >= thresholds).astype(int)
    rows = []
    for i, label in enumerate(labels):
        truth, guess = targets[:, i], predicted[:, i]
        tn, fp, fn, tp = confusion_matrix(truth, guess, labels=[0, 1]).ravel()
        precision, recall, f1, _ = precision_recall_fscore_support(truth, guess, average="binary", zero_division=0)
        rows.append({
            "label": label, "positives": int(truth.sum()), "threshold": float(thresholds[i]),
            "accuracy": float((truth == guess).mean()),
            "precision": float(precision), "recall_sensitivity": float(recall),
            "specificity": float(tn / (tn + fp)) if tn + fp else None, "f1": float(f1),
            "roc_auc": _auc(roc_auc_score, truth, scores[:, i]),
            "average_precision": _auc(average_precision_score, truth, scores[:, i]),
            "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        })
    return rows


def _mean(rows, key):
    values = [r[key] for r in rows if r[key] is not None and r["positives"] > 0]
    return float(np.mean(values)) if values else None


def overall(targets, scores, thresholds, rows) -> dict:
    predicted = (scores >= thresholds).astype(int)
    abnormal, flagged = targets.any(axis=1), predicted.any(axis=1)
    return {
        "images": int(len(targets)),
        "macro_roc_auc": _mean(rows, "roc_auc"),
        "macro_recall": _mean(rows, "recall_sensitivity"),
        "macro_precision": _mean(rows, "precision"),
        "macro_f1": _mean(rows, "f1"),
        "micro_f1": float(f1_score(targets, predicted, average="micro", zero_division=0)),
        "label_accuracy": float(1 - hamming_loss(targets, predicted)),
        "label_accuracy_if_always_negative": float(1 - targets.mean()),
        "exact_match_accuracy": float((targets == predicted).all(axis=1).mean()),
        "abnormal_vs_normal": {
            "sensitivity": float(flagged[abnormal].mean()) if abnormal.any() else None,
            "specificity": float((~flagged[~abnormal]).mean()) if (~abnormal).any() else None,
        },
    }
