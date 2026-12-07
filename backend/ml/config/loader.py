"""Strict loading of the exported configuration. Nothing important is defaulted silently."""
from pathlib import Path

from .readers import _choice, _parse_labels, _read, _require
from .schema import ModelConfig, ModelConfigError


def load_config(model_dir: Path) -> ModelConfig:
    labels = _parse_labels(_read(model_dir / "class_labels.json"))
    pre = _read(model_dir / "preprocessing_config.json")
    meta = _read(model_dir / "model_metadata.json")
    p, m = "preprocessing_config.json", "model_metadata.json"

    size = _require(pre, "image_size", p)
    if not (isinstance(size, list) and len(size) == 2 and all(isinstance(v, int) and v > 0 for v in size)):
        raise ModelConfigError("image_size must be [height, width].")

    norm = _require(pre, "normalization", p)
    kind = _choice(norm.get("type"), ("none", "rescale", "imagenet", "standardize", "per_image"), "normalization.type")
    if kind == "rescale":
        _require(norm, "scale", p)
    if kind == "standardize":
        for key in ("scale", "mean", "std"):
            _require(norm, key, p)
    color_mode = _choice(_require(pre, "color_mode", p), ("rgb", "grayscale"), "color_mode")
    if kind == "imagenet" and color_mode != "rgb":
        raise ModelConfigError('"imagenet" normalization requires color_mode "rgb".')

    task = _choice(_require(meta, "task_type", m), ("multilabel", "multiclass", "binary"), "task_type")
    if task == "binary" and len(labels) != 2:
        raise ModelConfigError("A binary model needs exactly two labels: [negative, positive].")

    thresholds = meta.get("thresholds")
    if task == "multiclass":
        thresholds = {}
    else:
        if thresholds is None:
            raise ModelConfigError(f'{m} is missing "thresholds" (a number, or one per label).')
        names = labels if task == "multilabel" else labels[1:]
        if isinstance(thresholds, (int, float)):
            thresholds = {name: float(thresholds) for name in names}
        missing = [n for n in names if n not in thresholds]
        if missing:
            raise ModelConfigError(f"thresholds missing for: {', '.join(missing)}")
        thresholds = {n: float(thresholds[n]) for n in names}
        if not all(0 < t < 1 for t in thresholds.values()):
            raise ModelConfigError("thresholds must be between 0 and 1.")

    normal = meta.get("normal_label")
    if task == "binary":
        normal = labels[0]
    if normal is not None and normal not in labels:
        raise ModelConfigError("normal_label must be one of the class labels.")

    return ModelConfig(
        labels=labels,
        image_size=(size[0], size[1]),
        color_mode=color_mode,
        resize_backend=_choice(_require(pre, "resize_backend", p), ("tensorflow", "pillow", "opencv"), "resize_backend"),
        resize_mode=_choice(_require(pre, "resize_mode", p), ("stretch", "pad", "center_crop"), "resize_mode"),
        interpolation=_choice(
            _require(pre, "interpolation", p), ("bilinear", "bicubic", "nearest", "area", "lanczos"), "interpolation"
        ),
        antialias=bool(pre.get("antialias", False)),
        normalization=norm,
        model_name=str(_require(meta, "model_name", m)),
        model_version=str(_require(meta, "model_version", m)),
        task_type=task,
        outputs_are_logits=bool(_require(meta, "outputs_are_logits", m)),
        thresholds=thresholds,
        normal_label=normal,
        gradcam_layer=meta.get("gradcam_layer"),
    )
