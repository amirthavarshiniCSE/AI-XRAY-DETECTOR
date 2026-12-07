"""Counts for the signed-in user's dashboard. These describe usage, not model accuracy."""
from collections import Counter
from datetime import datetime, timezone

from .context import Context


def _last_months(count: int) -> list[str]:
    now = datetime.now(timezone.utc)
    total = now.year * 12 + now.month - 1
    return [f"{m // 12}-{m % 12 + 1:02d}" for m in range(total - count + 1, total + 1)]


def summary(ctx: Context, user: dict) -> dict:
    findings, months, statuses, verdicts = Counter(), Counter(), Counter(), Counter()
    analyses = 0
    fields = {"predicted_findings.label": 1, "created_at": 1, "review.status": 1, "review.verdicts": 1}
    for record in ctx.predictions.all_for_user(user["_id"], fields):
        analyses += 1
        findings.update(f["label"] for f in record.get("predicted_findings", []))
        months[f"{record['created_at']:%Y-%m}"] += 1
        review = record.get("review")
        statuses[review["status"] if review else "pending"] += 1
        verdicts.update(v["verdict"] for v in (review or {}).get("verdicts", []))
    _, patients = ctx.patients.search(user["_id"], "", 0, 1)
    return {
        "patients": patients,
        "analyses": analyses,
        "findings": [{"label": k, "count": v} for k, v in findings.most_common(10)],
        "by_month": [{"month": m, "count": months[m]} for m in _last_months(6)],
        "review_status": {k: statuses[k] for k in ("pending", "confirmed", "rejected", "needs_follow_up")},
        "verdicts": {k: verdicts[k] for k in ("agree", "disagree", "uncertain")},
    }
