"""Past analyses."""
from typing import Literal

from fastapi import APIRouter, Depends

from ...core.responses import ok
from ...services import history_service
from ..deps import Page, current_user, get_context, paging

router = APIRouter(tags=["history"])


@router.get("/history")
def history(patient_id: str | None = None,
            review_status: Literal["pending", "confirmed", "rejected", "needs_follow_up"] | None = None,
            page: Page = Depends(paging), user=Depends(current_user), ctx=Depends(get_context)):
    return ok(history_service.page(ctx, user, patient_id, review_status, page.number, page.size))
