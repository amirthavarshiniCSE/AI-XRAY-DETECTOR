"""Inference module: every configuration path, using untrained fixture models."""
import io

import numpy as np
import pytest
from PIL import Image

from ml.inference import load_model_service
from ml.preprocessing import InvalidImage

from .fixtures import write_model_dir, xray_bytes


def test_missing_files_are_reported_not_faked(tmp_path):
    service = load_model_service(tmp_path)
    assert not service.ready
    assert "chest_xray_model.keras" in service.status_message


@pytest.mark.parametrize("options,layer", [
    (dict(nested=False), "conv_last"),
    (dict(nested=True), "backbone"),
    (dict(nested=True, base_pooling="avg"), "backbone/conv_last"),
    (dict(task="multiclass"), "backbone"),
    (dict(task="binary"), "backbone"),
    (dict(logits=True), "backbone"),
    (dict(resize_mode="pad", backend="pillow"), "backbone"),
    (dict(resize_mode="center_crop", backend="opencv", color_mode="grayscale"), "backbone"),
])
def test_analysis(tmp_path, options, layer):
    service = load_model_service(write_model_dir(tmp_path, **options))
    assert service.ready, service.status_message
    assert service.gradcam_layer == layer
    result = service.analyze(xray_bytes())
    assert result.gradcam["note"] is None
    assert result.original.shape == result.heatmap.shape == result.overlay.shape == (260, 300, 3)
    assert all(0 <= s["probability"] <= 1 for s in result.scores)
    if options.get("task") in ("multiclass", "binary"):
        assert sum(s["probability"] for s in result.scores) == pytest.approx(1, abs=1e-4)
    # Instrumentation is fully removed and results are repeatable.
    again = service.analyze(xray_bytes())
    assert [s["probability"] for s in again.scores] == [s["probability"] for s in result.scores]


def test_nested_densenet121_gradcam_is_informative(tmp_path):
    service = load_model_service(write_model_dir(tmp_path, densenet=True))
    assert service.ready, service.status_message
    assert service.gradcam_layer == "densenet121"
    result = service.analyze(xray_bytes())
    assert result.gradcam["note"] is None


def test_colour_photo_and_corrupt_data_rejected(tmp_path):
    service = load_model_service(write_model_dir(tmp_path))
    colour = io.BytesIO()
    Image.fromarray(np.dstack([np.full((200, 200), v, np.uint8) for v in (220, 40, 40)])).save(colour, "PNG")
    for data in (colour.getvalue(), b"not an image", xray_bytes()[:100]):
        with pytest.raises(InvalidImage):
            service.analyze(data)


def test_wrong_label_count_is_refused(tmp_path):
    write_model_dir(tmp_path)
    (tmp_path / "class_labels.json").write_text('["only one"]')
    assert not load_model_service(tmp_path).ready


def test_gradcam_matches_independent_computation():
    """Compare against the textbook method on a split DenseNet121 (backbone + head)."""
    import keras
    import tensorflow as tf

    from ml.explain.gradcam import compute_heatmap
    from ml.explain.target_layer import find_target_layer

    keras.utils.set_random_seed(3)
    base = keras.applications.DenseNet121(include_top=False, weights=None, input_shape=(96, 96, 3))
    inputs = keras.Input((96, 96, 3))
    pooled = keras.layers.GlobalAveragePooling2D()(base(inputs))
    head = keras.layers.Dense(4, activation="sigmoid")
    model = keras.Model(inputs, head(pooled))
    batch = np.random.default_rng(1).random((1, 96, 96, 3)).astype(np.float32)
    layer = find_target_layer(model, (96, 96, 3))
    informative = 0
    for index in range(4):
        features = base(batch, training=False)
        with tf.GradientTape() as tape:
            tape.watch(features)
            logits = tf.reduce_mean(features, axis=(1, 2)) @ head.kernel + head.bias
            score = logits[0, index]
        weights = tf.reduce_mean(tape.gradient(score, features), axis=(1, 2))
        expected = tf.nn.relu(tf.reduce_sum(features * weights[:, None, None, :], axis=-1))[0].numpy()
        if expected.max() > 0:
            expected = expected / expected.max()
            informative += 1
        actual = compute_heatmap(model, batch, index, layer)
        np.testing.assert_allclose(actual, expected, atol=1e-4)
    assert informative > 0
    assert head.activation is keras.activations.sigmoid  # restored after Grad-CAM
