"""Colour heatmap and overlay images."""
import cv2
import numpy as np


def render(rgb: np.ndarray, heat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Returns (coloured heatmap, overlay) as RGB uint8 arrays."""
    colored = cv2.cvtColor(cv2.applyColorMap((heat * 255).astype(np.uint8), cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)
    alpha = (0.55 * heat)[..., None]
    return colored, (rgb * (1 - alpha) + colored * alpha).astype(np.uint8)
