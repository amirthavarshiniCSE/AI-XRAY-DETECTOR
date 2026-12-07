"""Clinician review."""
from fastapi import APIRouter, Depends

from ...core.responses import ok
from ...schemas.review import ReviewIn
from ...services import review_service
from ..deps import current_user, get_context

router = APIRouter(prefix="/reports", tags=["reviews"])


@router.put("/{report_id}/review")
def save(report_id: str, body: ReviewIn, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(review_service.save_review(ctx, user, report_id, body))
