"""Grad-CAM computed during a normal forward pass."""
from contextlib import contextmanager

import keras
import numpy as np
import tensorflow as tf

from .errors import GradCamError
from .hooks import observe, walk_layers


@contextmanager
def _linear_head(model):
    """Differentiate the pre-activation score, so a saturated sigmoid does not blank the map."""
    last = model.layers[-1]
    activation = getattr(last, "activation", None)
    swap = activation in (keras.activations.sigmoid, keras.activations.softmax)
    if swap:
        last.activation = keras.activations.linear
    try:
        yield
    finally:
        if swap:
            last.activation = activation


def compute_heatmap(model, batch: np.ndarray, class_index: int, layer_path: str, negate: bool = False) -> np.ndarray:
    """Returns a 2-D array in [0, 1] at feature-map resolution (all zeros if nothing is positive)."""
    layers = [(p, layer) for p, layer in walk_layers(model) if p == layer_path]
    captured = {}
    with tf.GradientTape() as tape:

        def capture(_, output):
            tape.watch(output)
            captured["features"] = output

        with _linear_head(model), observe(layers, capture):
            predictions = model(tf.convert_to_tensor(batch), training=False)
        if "features" not in captured:
            raise GradCamError("The target layer was not executed.")
        score = predictions[0, class_index]
        if negate:
            score = -score
    gradients = tape.gradient(score, captured["features"])
    if gradients is None:
        raise GradCamError("The target layer is not connected to the output.")
    features = tf.cast(captured["features"][0], tf.float32)
    weights = tf.reduce_mean(tf.cast(gradients[0], tf.float32), axis=(0, 1))
    cam = tf.nn.relu(tf.reduce_sum(features * weights, axis=-1)).numpy()
    peak = float(cam.max())
    return (cam / peak if peak > 0 else np.zeros_like(cam)).astype(np.float32)
