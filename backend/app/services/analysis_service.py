"""Runs a new analysis and saves its images, record and report."""
from datetime import datetime, timezone

from PIL import Image

from ..core.storage import new_report_id
from . import audit_service, patient_service, report_service
from .clinical.explanations import build_explanations
from .clinical.gradcam_text import gradcam_text
from .context import Context
from .model_guard import require_model, run_model


def _record(ctx: Context, user: dict, patient: dict, report_id: str, analysis) -> dict:
    base = f"{user['_id']}/{report_id}"
    explanations, follow_up = build_explanations(analysis.findings)
    config = ctx.model.config
    return {
        "report_id": report_id,
        "user_id": user["_id"],
        "patient_id": patient["patient_id"],
        "patient_snapshot": patient_service.public_patient(patient),
        "image_reference": f"{base}/original.png",
        "predicted_findings": analysis.findings,
        "prediction_scores": analysis.scores,
        "gradcam_reference": {k: f"{base}/{k}.png" for k in ("heatmap", "overlay")},
        "gradcam": analysis.gradcam,
        "gradcam_text": gradcam_text(analysis.gradcam),
        "explanations": explanations,
        "follow_up": follow_up,
        "task_type": config.task_type,
        "model_name": config.model_name,
        "model_version": config.model_version,
        "report_reference": f"{base}/report.pdf",
        "review": None,
        "created_at": datetime.now(timezone.utc),
    }


def analyse(ctx: Context, user: dict, patient_id: str, data: bytes) -> dict:
    # Identity details come from the database, never from the upload request.
    patient = patient_service.get_owned(ctx, user, patient_id)
    require_model(ctx.model)
    analysis = run_model(ctx.model.analyze, data)

    user_id, report_id = str(user["_id"]), new_report_id()
    ctx.storage.create_report_dir(user_id, report_id)
    try:
        # Re-encoding drops EXIF and any other metadata embedded in the upload.
        for kind in ("original", "heatmap", "overlay"):
            Image.fromarray(getattr(analysis, kind)).save(ctx.storage.file(user_id, report_id, kind), "PNG")
        record = _record(ctx, user, patient, report_id, analysis)
        report_service.write_pdf(ctx, record)
        ctx.predictions.insert(record)
    except Exception:
        ctx.storage.delete_report(user_id, report_id)  # no orphaned medical files
        raise
    audit_service.record(ctx, user["_id"], "analysis.created", report_id)
    return report_service.public_report(record)
