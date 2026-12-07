"""Plain-language location of a heatmap."""
import numpy as np


def describe_region(heat: np.ndarray) -> str:
    """Plain-language location of the strongest activation."""
    ys, xs = np.nonzero(heat >= 0.6 * heat.max())
    weights = heat[ys, xs]
    y = float(np.average(ys, weights=weights)) / heat.shape[0]
    x = float(np.average(xs, weights=weights)) / heat.shape[1]
    vertical = "upper" if y < 0.38 else "lower" if y > 0.62 else "middle"
    horizontal = "left side" if x < 0.4 else "right side" if x > 0.6 else "centre"
    return f"{vertical} {horizontal} of the image"
