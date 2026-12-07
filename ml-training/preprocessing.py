"""Image loading, resizing, normalisation and augmentation.

The web application repeats these exact steps (TensorFlow decode, bilinear resize without
antialiasing, then normalisation). If you change anything here, update config.preprocessing_config.
"""
import keras
import numpy as np
import tensorflow as tf

from config import IMAGE_SIZE, LABELS, NORMALIZATION, SEED

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def decode_and_resize(data):
    """PNG/JPEG bytes -> float image of shape (224, 224, 3) with values 0..255."""
    image = tf.io.decode_image(data, channels=3, expand_animations=False)
    image.set_shape((None, None, 3))
    return tf.image.resize(image, IMAGE_SIZE, method="bilinear", antialias=False)


def normalize(images, architecture: str):
    spec = NORMALIZATION[architecture]
    images = tf.cast(images, tf.float32)
    if spec["type"] == "rescale":
        return images * spec["scale"]
    return (images / 255.0 - tf.constant(IMAGENET_MEAN)) / tf.constant(IMAGENET_STD)


def load_image(path, architecture: str) -> np.ndarray:
    """One image file -> a batch of one, ready for the model."""
    try:
        resized = decode_and_resize(tf.io.read_file(str(path)))
    except (tf.errors.OpError, ValueError) as error:
        raise ValueError(f"Could not read an image from {path}") from error
    return normalize(resized, architecture).numpy()[None]


def build_augmentation() -> keras.Sequential:
    """Small, anatomically plausible changes.

    No horizontal flip: the heart sits on one side, so a mirrored chest is a different anatomy.
    """
    return keras.Sequential([
        keras.layers.RandomRotation(0.02, fill_mode="constant", seed=SEED),        # about +/- 7 degrees
        keras.layers.RandomTranslation(0.05, 0.05, fill_mode="constant", seed=SEED),
        keras.layers.RandomZoom(0.08, fill_mode="constant", seed=SEED),
        keras.layers.RandomContrast(0.1, value_range=(0, 255), seed=SEED),
        keras.layers.RandomBrightness(0.08, value_range=(0, 255), seed=SEED),
    ], name="augmentation")


def make_dataset(frame, architecture: str, batch_size: int, training: bool = False) -> tf.data.Dataset:
    """A streaming pipeline, so the dataset never has to fit in memory.

    Augmentation and shuffling happen only when training=True. Validation and test order is
    preserved, which lets predictions be matched back to labels.
    """
    paths = frame["path"].to_numpy(dtype=str)
    targets = frame[LABELS].to_numpy(dtype=np.float32)
    dataset = tf.data.Dataset.from_tensor_slices((paths, targets))
    if training:
        dataset = dataset.shuffle(len(frame), seed=SEED, reshuffle_each_iteration=True)
    dataset = dataset.map(lambda p, y: (decode_and_resize(tf.io.read_file(p)), y),
                          num_parallel_calls=tf.data.AUTOTUNE)
    dataset = dataset.batch(batch_size)
    if training:
        augment = build_augmentation()
        dataset = dataset.map(lambda x, y: (tf.clip_by_value(augment(x, training=True), 0, 255), y),
                              num_parallel_calls=tf.data.AUTOTUNE)
    dataset = dataset.map(lambda x, y: (normalize(x, architecture), y), num_parallel_calls=tf.data.AUTOTUNE)
    return dataset.prefetch(tf.data.AUTOTUNE)
