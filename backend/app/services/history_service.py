"""List of past analyses."""
from . import patient_service
from .context import Context


def _summary(record: dict) -> dict:
    review = record.get("review")
    return {
        "report_id": record["report_id"],
        "patient_id": record["patient_id"],
        "patient_name": record["patient_snapshot"]["name"],
        "examination_date": record["patient_snapshot"]["examination_date"],
        "findings": [f["label"] for f in record["predicted_findings"]],
        "review_status": review["status"] if review else "pending",
        "model_version": record["model_version"],
        "created_at": record["created_at"],
    }


def page(ctx: Context, user: dict, patient_id: str | None, review_status: str | None,
         number: int, size: int) -> dict:
    if patient_id:
        patient_service.get_owned(ctx, user, patient_id)
    records, total = ctx.predictions.page(user["_id"], patient_id, review_status, (number - 1) * size, size)
    return {"items": [_summary(r) for r in records], "total": total, "page": number, "page_size": size}
