"""Inference result types."""
from dataclasses import dataclass

import numpy as np


class InferenceError(Exception):
    pass


@dataclass
class Analysis:
    scores: list[dict]      # [{"label", "probability", "threshold"}] in model output order
    findings: list[dict]    # abnormal labels considered positive, highest first
    original: np.ndarray    # RGB uint8
    heatmap: np.ndarray     # RGB uint8
    overlay: np.ndarray     # RGB uint8
    gradcam: dict


@dataclass
class Explanation:
    heatmap: np.ndarray
    overlay: np.ndarray
    gradcam: dict
