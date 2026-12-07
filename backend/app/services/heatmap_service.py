"""Grad-CAM for any category of a stored analysis, generated on demand."""
from pathlib import Path

from PIL import Image

from ..core.responses import ApiError
from . import report_service
from .clinical.gradcam_text import gradcam_text
from .context import Context
from .model_guard import require_model, run_model


def _index(record: dict, label: str) -> int:
    labels = [s["label"] for s in record["prediction_scores"]]
    if label not in labels:
        raise ApiError(422, "unknown_category", "That category is not part of this report.")
    return labels.index(label)


def create(ctx: Context, user: dict, report_id: str, label: str) -> dict:
    record = report_service.get_owned(ctx, user, report_id)
    index = _index(record, label)
    require_model(ctx.model)
    config = ctx.model.config
    if (config.model_name, config.model_version) != (record["model_name"], record["model_version"]):
        raise ApiError(409, "model_changed", "This result came from a different model version, "
                                             "so a new heatmap would not explain it.")
    original = report_service.image_path(ctx, user, report_id, "original")
    explanation = run_model(ctx.model.explain, original.read_bytes(), label)
    for kind in ("heatmap", "overlay"):
        path = ctx.storage.category_file(str(user["_id"]), report_id, kind, index)
        Image.fromarray(getattr(explanation, kind)).save(path, "PNG")
    return {"index": index, "label": label, "text": gradcam_text(explanation.gradcam)}


def image_path(ctx: Context, user: dict, report_id: str, index: int, kind: str) -> Path:
    report_service.get_owned(ctx, user, report_id)
    path = ctx.storage.category_file(str(user["_id"]), report_id, kind, index)
    if not path.is_file():
        raise ApiError(404, "file_not_found", "Generate this heatmap first.")
    return path
