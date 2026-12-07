"""Profile, password and activity log."""
from fastapi import APIRouter, Depends, Request

from ...core.responses import ok
from ...schemas.auth import ChangePasswordIn, ProfileIn
from ...services import account_service, audit_service
from ..deps import Page, current_user, get_context, paging

router = APIRouter(prefix="/account", tags=["account"])


@router.put("/profile")
def update_profile(body: ProfileIn, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(account_service.update_profile(ctx, user, body))


@router.put("/password")
def change_password(body: ChangePasswordIn, request: Request, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(account_service.change_password(ctx, user, body, request.app.state.login_limiter))


@router.get("/activity")
def activity(page: Page = Depends(paging), user=Depends(current_user), ctx=Depends(get_context)):
    return ok(audit_service.list_activity(ctx, user, page.number, page.size))
