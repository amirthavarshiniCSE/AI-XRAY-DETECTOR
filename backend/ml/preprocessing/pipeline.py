"""Uploaded bytes to model input tensor."""
import numpy as np

from ..config import ModelConfig
from .decoding import _decode
from .geometry import Geometry
from .normalization import _normalize
from .resizing import _resize


def preprocess(data: bytes, rgb: np.ndarray, config: ModelConfig) -> tuple[np.ndarray, Geometry]:
    array = _decode(data, rgb, config)
    oh, ow = array.shape[:2]
    th, tw = config.image_size
    if config.resize_mode == "stretch":
        out, box = _resize(array, (th, tw), config), (0, 0, oh, ow)
    elif config.resize_mode == "center_crop":
        scale = max(th / oh, tw / ow)
        ch, cw = min(oh, round(th / scale)), min(ow, round(tw / scale))
        top, left = (oh - ch) // 2, (ow - cw) // 2
        crop = np.ascontiguousarray(array[top:top + ch, left:left + cw])
        out, box = _resize(crop, (th, tw), config), (top, left, ch, cw)
    else:  # pad: keep aspect ratio, centre on black
        scale = min(th / oh, tw / ow)
        nh, nw = max(1, round(oh * scale)), max(1, round(ow * scale))
        top, left = (th - nh) // 2, (tw - nw) // 2
        out = np.zeros((th, tw, array.shape[2]), np.float32)
        out[top:top + nh, left:left + nw] = _resize(array, (nh, nw), config)
        box = (top, left, nh, nw)
    batch = _normalize(out, config.normalization).astype(np.float32)[None]
    return batch, Geometry(config.resize_mode, (oh, ow), box)
