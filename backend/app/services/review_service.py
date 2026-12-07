"""A clinician's assessment of an AI result. The AI output itself is never altered."""
from datetime import datetime, timezone

from ..core.responses import ApiError
from ..schemas.review import ReviewIn
from . import audit_service, report_service
from .context import Context


def save_review(ctx: Context, user: dict, report_id: str, body: ReviewIn) -> dict:
    record = report_service.get_owned(ctx, user, report_id)
    known = {s["label"] for s in record["prediction_scores"]}
    labels = [v.label for v in body.verdicts]
    if len(set(labels)) != len(labels) or not set(labels) <= known:
        raise ApiError(422, "invalid_verdicts", "Each verdict must refer to a different category in this report.")
    review = {**body.model_dump(), "reviewer_name": user["name"], "reviewed_at": datetime.now(timezone.utc)}
    ctx.predictions.set_review(user["_id"], report_id, review)
    # The cached PDF is now out of date; it is rebuilt on the next download.
    ctx.storage.file(str(user["_id"]), report_id, "report").unlink(missing_ok=True)
    audit_service.record(ctx, user["_id"], "report.reviewed", report_id)
    return report_service.public_report({**record, "review": review})
