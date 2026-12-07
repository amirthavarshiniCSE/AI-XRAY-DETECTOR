"""The two architectures: a CNN built from scratch, and DenseNet121 with transfer learning.

Both end in 14 SIGMOID outputs, one independent yes/no per finding, because one X-ray can show
several findings at once. (Softmax would force the 14 scores to compete and sum to 1.)
"""
import keras
from keras import layers

from config import IMAGE_SIZE, LABELS

INPUT_SHAPE = (*IMAGE_SIZE, 3)


def conv_block(x, filters: int, name: str):
    """Convolution finds patterns, batch norm stabilises, ReLU adds non-linearity, pooling shrinks."""
    for i in (1, 2):
        x = layers.Conv2D(filters, 3, padding="same", use_bias=False, name=f"{name}_conv{i}")(x)
        x = layers.BatchNormalization(name=f"{name}_bn{i}")(x)
        x = layers.ReLU(name=f"{name}_relu{i}")(x)
    return layers.MaxPooling2D(name=f"{name}_pool")(x)


def build_cnn(dropout: float = 0.4) -> keras.Model:
    inputs = keras.Input(INPUT_SHAPE, name="xray")
    x = inputs
    for i, filters in enumerate((32, 64, 128, 256, 512), start=1):
        x = conv_block(x, filters, f"block{i}")
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, use_bias=False)(x)  # fully connected layer
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.Dropout(dropout)(x)            # randomly switches units off to reduce overfitting
    outputs = layers.Dense(len(LABELS), activation="sigmoid", dtype="float32", name="findings")(x)
    return keras.Model(inputs, outputs, name="custom_cnn")


def build_densenet121(dropout: float = 0.3, weights: str | None = "imagenet") -> keras.Model:
    """DenseNet121 pretrained on ImageNet, with a new classification head. Starts frozen."""
    base = keras.applications.DenseNet121(include_top=False, weights=weights, input_shape=INPUT_SHAPE)
    base.trainable = False
    inputs = keras.Input(INPUT_SHAPE, name="xray")
    x = base(inputs, training=False)  # keeps batch-norm statistics fixed, also while fine-tuning
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(dropout)(x)
    outputs = layers.Dense(len(LABELS), activation="sigmoid", dtype="float32", name="findings")(x)
    return keras.Model(inputs, outputs, name="densenet121_transfer")


def unfreeze_densenet(model: keras.Model, layer_count: int = 120) -> None:
    """Second training stage: let the last layers of DenseNet adapt to X-rays."""
    base = model.get_layer("densenet121")
    base.trainable = True
    for layer in base.layers[:-layer_count]:
        layer.trainable = False
    for layer in base.layers:
        if isinstance(layer, layers.BatchNormalization):
            layer.trainable = False


def build_model(architecture: str, weights: str | None = "imagenet") -> keras.Model:
    if architecture == "cnn":
        return build_cnn()
    if architecture == "densenet121":
        return build_densenet121(weights=weights)
    raise ValueError(f"Unknown architecture: {architecture!r} (use 'cnn' or 'densenet121')")
