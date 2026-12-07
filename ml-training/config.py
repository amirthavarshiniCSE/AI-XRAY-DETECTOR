"""Settings shared by every script.

LABELS is the order of the model's 14 outputs. "No Finding" is deliberately NOT an output:
a normal image is one where all 14 targets are 0.
"""
from pathlib import Path

LABELS = [
    "Atelectasis", "Cardiomegaly", "Effusion", "Infiltration", "Mass", "Nodule", "Pneumonia",
    "Pneumothorax", "Consolidation", "Edema", "Emphysema", "Fibrosis", "Pleural_Thickening", "Hernia",
]
NO_FINDING = "No Finding"

IMAGE_SIZE = (224, 224)
SEED = 42

# One entry per architecture: how pixels are normalised for it.
NORMALIZATION = {
    "cnn": {"type": "rescale", "scale": 1 / 255},  # pixels in [0, 1]
    "densenet121": {"type": "imagenet"},           # what the pretrained weights expect
}
ARCHITECTURES = tuple(NORMALIZATION)


def preprocessing_config(architecture: str) -> dict:
    """The exact recipe saved beside the model and read by the web application."""
    return {
        "image_size": list(IMAGE_SIZE),
        "color_mode": "rgb",
        "resize_backend": "tensorflow",
        "resize_mode": "stretch",
        "interpolation": "bilinear",
        "antialias": False,
        "normalization": NORMALIZATION[architecture],
    }


def run_dir(output_dir, architecture: str) -> Path:
    return Path(output_dir) / architecture
