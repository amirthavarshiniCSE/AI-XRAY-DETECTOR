"""Stored results, private files and the PDF."""
from pathlib import Path

from ..core.responses import ApiError
from . import audit_service
from .clinical.disclaimer import DISCLAIMER
from .context import Context
from .report.builder import build_report

PUBLIC_FIELDS = ("report_id", "patient_id", "patient_snapshot", "predicted_findings", "prediction_scores",
                 "gradcam", "gradcam_text", "explanations", "follow_up", "task_type", "model_name",
                 "model_version", "created_at")


def public_report(record: dict) -> dict:
    return {**{k: record[k] for k in PUBLIC_FIELDS}, "review": record.get("review"), "disclaimer": DISCLAIMER}


def get_owned(ctx: Context, user: dict, report_id: str) -> dict:
    record = ctx.predictions.get(user["_id"], report_id)
    if record is None:
        raise ApiError(404, "report_not_found", "Report not found.")
    return record


def _images(ctx: Context, record: dict) -> dict[str, Path]:
    user_id = str(record["user_id"])
    return {k: ctx.storage.file(user_id, record["report_id"], k) for k in ("original", "heatmap", "overlay")}


def write_pdf(ctx: Context, record: dict) -> Path:
    path = ctx.storage.file(str(record["user_id"]), record["report_id"], "report")
    build_report(path, ctx.settings.app_name, record, _images(ctx, record))
    return path


def image_path(ctx: Context, user: dict, report_id: str, kind: str) -> Path:
    path = _images(ctx, get_owned(ctx, user, report_id))[kind]
    if not path.is_file():
        raise ApiError(404, "file_not_found", "Image file is no longer available.")
    return path


def pdf_path(ctx: Context, user: dict, report_id: str) -> Path:
    record = get_owned(ctx, user, report_id)
    path = ctx.storage.file(str(user["_id"]), report_id, "report")
    if not path.is_file():  # first download after a review, or a lost file
        if not all(p.is_file() for p in _images(ctx, record).values()):
            raise ApiError(404, "file_not_found", "Report files are no longer available.")
        write_pdf(ctx, record)
    audit_service.record(ctx, user["_id"], "report.downloaded", report_id)
    return path


def view(ctx: Context, user: dict, report_id: str) -> dict:
    record = get_owned(ctx, user, report_id)
    audit_service.record(ctx, user["_id"], "report.viewed", report_id)
    return public_report(record)


def delete(ctx: Context, user: dict, report_id: str) -> None:
    get_owned(ctx, user, report_id)
    ctx.storage.delete_report(str(user["_id"]), report_id)
    ctx.predictions.delete(user["_id"], report_id)
    audit_service.record(ctx, user["_id"], "analysis.deleted", report_id)
