"""Finds the last spatial feature map of the actual architecture."""
import tensorflow as tf

from .errors import GradCamError
from .hooks import observe, walk_layers


def _is_feature_map(output, input_size) -> bool:
    shape = getattr(output, "shape", None)
    if shape is None or len(shape) != 4:
        return False
    h, w = shape[1], shape[2]
    return bool(h and w and 1 < h < input_size[0] and 1 < w < input_size[1])


def find_target_layer(model, input_shape: tuple, requested: str | None = None) -> str:
    """Returns the path of the layer producing the last spatial feature map."""
    layers = list(walk_layers(model))
    if requested:
        matches = [p for p, _ in layers if p == requested or p.split("/")[-1] == requested]
        if len(matches) != 1:
            raise GradCamError(f'gradcam_layer "{requested}" matches {len(matches)} layers; use "submodel/layer".')
        return matches[0]
    seen: list[str] = []

    def record(path, output):
        if _is_feature_map(output, input_shape[:2]):
            seen.append(path)

    with observe(layers, record):
        model(tf.zeros((1, *input_shape)), training=False)
    if not seen:
        raise GradCamError("No convolutional feature map found in this model.")
    return seen[-1]
