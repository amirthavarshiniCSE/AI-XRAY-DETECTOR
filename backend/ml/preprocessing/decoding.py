"""Decoding with the library used in training."""
import cv2
import numpy as np
from PIL import Image

from ..config import ModelConfig
from .errors import InvalidImage


def _decode(data: bytes, rgb: np.ndarray, config: ModelConfig) -> np.ndarray:
    """Decodes with the same library used for training."""
    c = config.channels
    sixteen_bit = data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 24 and data[24] == 16
    if config.resize_backend == "tensorflow":
        import tensorflow as tf

        return tf.io.decode_image(data, channels=c, expand_animations=False).numpy()
    if config.resize_backend == "opencv" and not sixteen_bit:
        flag = cv2.IMREAD_COLOR if c == 3 else cv2.IMREAD_GRAYSCALE
        array = cv2.imdecode(np.frombuffer(data, np.uint8), flag | cv2.IMREAD_IGNORE_ORIENTATION)
        if array is None:
            raise InvalidImage("The image could not be decoded.")
        return cv2.cvtColor(array, cv2.COLOR_BGR2RGB) if c == 3 else array[..., None]
    if c == 3:
        return rgb
    return np.array(Image.fromarray(rgb).convert("L"))[..., None]
