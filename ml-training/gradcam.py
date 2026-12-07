"""Grad-CAM: which image regions pushed a finding's score up.

It watches the last convolutional feature map during a normal forward pass, so it works both for
the flat CNN and for DenseNet121 nested inside the transfer-learning model.

    python gradcam.py --model outputs/densenet121/model.keras --image xray.png \
        --arch densenet121 --label Effusion --out gradcam.png
"""
import argparse
from contextlib import contextmanager

import cv2
import keras
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import tensorflow as tf  # noqa: E402

import config  # noqa: E402
from hooks import observe, walk_layers  # noqa: E402
from preprocessing import load_image  # noqa: E402


def find_target_layer(model) -> str:
    """The last layer that still outputs a spatial map (height and width greater than 1)."""
    seen: list[str] = []

    def record(path, output):
        shape = getattr(output, "shape", ())
        if len(shape) == 4 and 1 < shape[1] < config.IMAGE_SIZE[0]:
            seen.append(path)

    with observe(list(walk_layers(model)), record):
        model(tf.zeros((1, *config.IMAGE_SIZE, 3)), training=False)
    if not seen:
        raise ValueError("This model has no convolutional feature map for Grad-CAM.")
    return seen[-1]


@contextmanager
def linear_output(model):
    """Differentiate the score before the sigmoid, which would otherwise flatten the gradient."""
    last = model.layers[-1]
    activation = last.activation
    last.activation = keras.activations.linear
    try:
        yield
    finally:
        last.activation = activation


def compute_heatmap(model, batch: np.ndarray, class_index: int, layer_path: str | None = None) -> np.ndarray:
    """2-D array in [0, 1] at feature-map resolution."""
    layer_path = layer_path or find_target_layer(model)
    layer = [(p, item) for p, item in walk_layers(model) if p == layer_path]
    captured = {}
    with tf.GradientTape() as tape:
        def capture(_, output):
            tape.watch(output)
            captured["map"] = output

        with linear_output(model), observe(layer, capture):
            score = model(tf.convert_to_tensor(batch), training=False)[0, class_index]
    gradients = tape.gradient(score, captured["map"])
    weights = tf.reduce_mean(gradients[0], axis=(0, 1))               # importance of each channel
    cam = tf.nn.relu(tf.reduce_sum(captured["map"][0] * weights, -1)).numpy()  # keep positive evidence
    return cam / cam.max() if cam.max() > 0 else cam


def overlay(original: np.ndarray, cam: np.ndarray, alpha: float = 0.55):
    """Returns (coloured heatmap, overlay) at the original image size, both RGB."""
    heat = np.clip(cv2.resize(cam, (original.shape[1], original.shape[0])), 0, 1)
    colored = cv2.cvtColor(cv2.applyColorMap((heat * 255).astype(np.uint8), cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)
    weight = (alpha * heat)[..., None]
    return colored, (original * (1 - weight) + colored * weight).astype(np.uint8)


def read_original(path) -> np.ndarray:
    return tf.io.decode_image(tf.io.read_file(str(path)), channels=3, expand_animations=False).numpy()


def save_figure(original, colored, blended, title: str, path) -> None:
    figure, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    for axis, image, name in zip(axes, (original, colored, blended), ("Original", "Grad-CAM heatmap", "Overlay")):
        axis.imshow(image)
        axis.set_title(name)
        axis.axis("off")
    figure.suptitle(f"{title} - model attention, not a disease outline")
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)


def explain(model, image_path, architecture: str, label: str, out_path) -> None:
    if label not in config.LABELS:
        raise ValueError(f"Unknown label {label!r}. Choose from: {', '.join(config.LABELS)}")
    original = read_original(image_path)
    cam = compute_heatmap(model, load_image(image_path, architecture), config.LABELS.index(label))
    colored, blended = overlay(original, cam)
    save_figure(original, colored, blended, label, out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a Grad-CAM figure.")
    parser.add_argument("--model", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--arch", choices=config.ARCHITECTURES, default="densenet121")
    parser.add_argument("--label", required=True)
    parser.add_argument("--out", default="gradcam.png")
    args = parser.parse_args()
    explain(keras.saving.load_model(args.model, compile=False), args.image, args.arch, args.label, args.out)
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
