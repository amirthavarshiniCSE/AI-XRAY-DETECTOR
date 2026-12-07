"""Resizing with the library used in training."""
import cv2
import numpy as np
from PIL import Image

from ..config import ModelConfig


def _resize(array: np.ndarray, size: tuple[int, int], config: ModelConfig) -> np.ndarray:
    h, w = size
    if config.resize_backend == "tensorflow":
        import tensorflow as tf

        method = {"lanczos": "lanczos3"}.get(config.interpolation, config.interpolation)
        resized = tf.image.resize(array, (h, w), method=method, antialias=config.antialias)
        return resized.numpy().astype(np.float32)
    channels = array.shape[2]
    if config.resize_backend == "opencv":
        flags = {"bilinear": cv2.INTER_LINEAR, "bicubic": cv2.INTER_CUBIC, "nearest": cv2.INTER_NEAREST,
                 "area": cv2.INTER_AREA, "lanczos": cv2.INTER_LANCZOS4}
        out = cv2.resize(array, (w, h), interpolation=flags[config.interpolation])
    else:
        filters = {"bilinear": Image.BILINEAR, "bicubic": Image.BICUBIC, "nearest": Image.NEAREST,
                   "area": Image.BOX, "lanczos": Image.LANCZOS}
        image = Image.fromarray(array if channels == 3 else array[..., 0])
        out = np.array(image.resize((w, h), filters[config.interpolation]))
    return out.reshape(h, w, channels).astype(np.float32)
