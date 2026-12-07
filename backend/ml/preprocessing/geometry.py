"""Mapping between the model input and the original image."""
from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class Geometry:
    """Where the model input came from, so Grad-CAM can be mapped back onto the original."""
    mode: str
    original: tuple[int, int]  # (h, w)
    box: tuple[int, int, int, int]  # top, left, height, width


def map_to_original(heatmap: np.ndarray, geometry: Geometry, input_size: tuple[int, int]) -> np.ndarray:
    """Maps a heatmap (any resolution, covering the model input) onto original image coordinates."""
    th, tw = input_size
    oh, ow = geometry.original
    full = cv2.resize(heatmap, (tw, th), interpolation=cv2.INTER_LINEAR)
    top, left, h, w = geometry.box
    if geometry.mode == "pad":
        return cv2.resize(full[top:top + h, left:left + w], (ow, oh))
    if geometry.mode == "center_crop":
        out = np.zeros((oh, ow), np.float32)
        out[top:top + h, left:left + w] = cv2.resize(full, (w, h))
        return out
    return cv2.resize(full, (ow, oh))
