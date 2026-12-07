"""Dashboard statistics."""
from fastapi import APIRouter, Depends

from ...core.responses import ok
from ...services import analytics_service
from ..deps import current_user, get_context

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def summary(user=Depends(current_user), ctx=Depends(get_context)):
    return ok(analytics_service.summary(ctx, user))
