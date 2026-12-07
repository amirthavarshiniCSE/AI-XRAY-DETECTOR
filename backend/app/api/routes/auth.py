"""Sign-up, sign-in, sign-out, current user, account deletion."""
from fastapi import APIRouter, Depends, Request

from ...core.responses import ok
from ...schemas.auth import DeleteAccountIn, LoginIn, RegisterIn
from ...services import account_service, auth_service
from ..deps import current_user, get_context

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(body: RegisterIn, ctx=Depends(get_context)):
    return ok(auth_service.register(ctx, body))


@router.post("/login")
def login(body: LoginIn, request: Request, ctx=Depends(get_context)):
    host = request.client.host if request.client else "-"
    return ok(auth_service.login(ctx, body, request.app.state.login_limiter, host))


@router.get("/me")
def me(user=Depends(current_user)):
    return ok(auth_service.public_user(user))


@router.post("/logout")
def logout(user=Depends(current_user), ctx=Depends(get_context)):
    auth_service.logout(ctx, user)
    return ok()


@router.delete("/me")
def delete_account(body: DeleteAccountIn, request: Request, user=Depends(current_user), ctx=Depends(get_context)):
    account_service.delete_account(ctx, user, body.password, request.app.state.login_limiter)
    return ok()
