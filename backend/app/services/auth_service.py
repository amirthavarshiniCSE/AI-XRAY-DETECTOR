"""Registration, login and logout."""
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from ..core.rate_limit import LoginLimiter
from ..core.responses import ApiError
from ..core.security import DUMMY_HASH, create_token, hash_password, verify_password
from ..schemas.auth import LoginIn, RegisterIn
from . import audit_service
from .context import Context


def public_user(user: dict) -> dict:
    return {"id": str(user["_id"]), "name": user["name"], "email": user["email"],
            "created_at": user.get("created_at")}


def session(ctx: Context, user: dict) -> dict:
    s = ctx.settings
    token = create_token(str(user["_id"]), user.get("token_version", 0), s.jwt_secret, s.access_token_minutes)
    return {"access_token": token, "token_type": "bearer", "user": public_user(user)}


def register(ctx: Context, body: RegisterIn) -> dict:
    try:
        user = ctx.users.insert({
            "name": body.name, "email": body.email.lower(), "password_hash": hash_password(body.password),
            "token_version": 0, "created_at": datetime.now(timezone.utc),
        })
    except DuplicateKeyError:
        raise ApiError(409, "email_taken", "An account with this email already exists.")
    audit_service.record(ctx, user["_id"], "account.registered")
    return session(ctx, user)


def login(ctx: Context, body: LoginIn, limiter: LoginLimiter, client_host: str) -> dict:
    email = body.email.lower()
    key = f"{client_host}|{email}"
    if limiter.blocked(key):
        raise ApiError(429, "too_many_attempts", "Too many failed attempts. Try again in a few minutes.")
    user = ctx.users.by_email(email)
    valid = verify_password(body.password, user["password_hash"] if user else DUMMY_HASH)
    if not (user and valid):
        limiter.record_failure(key)
        if user:
            audit_service.record(ctx, user["_id"], "auth.login_failed")
        raise ApiError(401, "invalid_credentials", "Incorrect email or password.")
    limiter.reset(key)
    audit_service.record(ctx, user["_id"], "auth.login")
    return session(ctx, user)


def logout(ctx: Context, user: dict) -> None:
    """Invalidates every token issued to this account."""
    ctx.users.revoke_tokens(user["_id"])
    audit_service.record(ctx, user["_id"], "auth.logout")
