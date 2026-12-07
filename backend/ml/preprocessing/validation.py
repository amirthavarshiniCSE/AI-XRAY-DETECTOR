"""Content-based image validation."""
import io

import numpy as np
from PIL import Image, UnidentifiedImageError

from .errors import InvalidImage

MAX_PIXELS = 40_000_000
MIN_SIDE = 64


def inspect_image(data: bytes) -> np.ndarray:
    """Validates by content (not by file name) and returns an 8-bit RGB array for display."""
    try:
        with Image.open(io.BytesIO(data)) as probe:
            if probe.format not in ("PNG", "JPEG"):
                raise InvalidImage("Only JPG, JPEG and PNG images are accepted.")
            width, height = probe.size
            if width * height > MAX_PIXELS:
                raise InvalidImage("Image dimensions are too large.")
            if min(width, height) < MIN_SIDE:
                raise InvalidImage(f"Image is too small (minimum {MIN_SIDE} pixels per side).")
            probe.load()
            if probe.mode.startswith("I"):  # 16-bit PNG: scale down rather than clip
                gray = (np.asarray(probe, dtype=np.uint32) >> 8).astype(np.uint8)
                return np.repeat(gray[..., None], 3, axis=2)
            return np.array(probe.convert("RGB"))
    except InvalidImage:
        raise
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise InvalidImage("The file is not a readable image or is corrupted.")


def check_looks_like_radiograph(rgb: np.ndarray) -> None:
    """Coarse guard against ordinary colour photos. It cannot prove an image is a chest X-ray."""
    sample = rgb[::4, ::4].astype(np.int16)
    spread = float(np.mean(sample.max(axis=2) - sample.min(axis=2)))
    if spread > 20:
        raise InvalidImage("This looks like a colour photograph. Upload a grayscale chest X-ray.")
    if float(sample.std()) < 5:
        raise InvalidImage("The image is almost blank.")
