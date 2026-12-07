"""The validated model configuration."""
from dataclasses import dataclass

MODEL_FILE = "chest_xray_model.keras"
REQUIRED_FILES = (MODEL_FILE, "class_labels.json", "preprocessing_config.json", "model_metadata.json")


class ModelConfigError(Exception):
    pass


@dataclass(frozen=True)
class ModelConfig:
    labels: list[str]
    image_size: tuple[int, int]  # (height, width)
    color_mode: str              # "rgb" | "grayscale"
    resize_backend: str          # "tensorflow" | "pillow" | "opencv"
    resize_mode: str             # "stretch" | "pad" | "center_crop"
    interpolation: str           # "bilinear" | "bicubic" | "nearest" | "area" | "lanczos"
    antialias: bool              # tensorflow backend only
    normalization: dict
    model_name: str
    model_version: str
    task_type: str               # "multilabel" | "multiclass" | "binary"
    outputs_are_logits: bool
    thresholds: dict[str, float]
    normal_label: str | None
    gradcam_layer: str | None

    @property
    def channels(self) -> int:
        return 3 if self.color_mode == "rgb" else 1
