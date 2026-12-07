"""Profile changes and complete data deletion."""
from ..core.rate_limit import LoginLimiter
from ..core.responses import ApiError
from ..core.security import hash_password, verify_password
from ..schemas.auth import ChangePasswordIn, ProfileIn
from . import audit_service, auth_service
from .context import Context


def _confirm_password(user: dict, password: str, limiter: LoginLimiter) -> None:
    key = f"confirm|{user['_id']}"
    if limiter.blocked(key):
        raise ApiError(429, "too_many_attempts", "Too many failed attempts. Try again in a few minutes.")
    if not verify_password(password, user["password_hash"]):
        limiter.record_failure(key)
        raise ApiError(403, "wrong_password", "Password is incorrect.")
    limiter.reset(key)


def update_profile(ctx: Context, user: dict, body: ProfileIn) -> dict:
    ctx.users.update(user["_id"], {"name": body.name})
    audit_service.record(ctx, user["_id"], "account.profile_updated")
    return auth_service.public_user({**user, "name": body.name})


def change_password(ctx: Context, user: dict, body: ChangePasswordIn, limiter: LoginLimiter) -> dict:
    """Signs out every other session and returns a fresh one for this device."""
    _confirm_password(user, body.current_password, limiter)
    ctx.users.update(user["_id"], {"password_hash": hash_password(body.new_password)})
    ctx.users.revoke_tokens(user["_id"])
    audit_service.record(ctx, user["_id"], "account.password_changed")
    return auth_service.session(ctx, ctx.users.by_id(user["_id"]))


def delete_account(ctx: Context, user: dict, password: str, limiter: LoginLimiter) -> None:
    _confirm_password(user, password, limiter)
    ctx.storage.delete_user(str(user["_id"]))
    for repository in (ctx.predictions, ctx.patients, ctx.audit):
        repository.delete_all_for_user(user["_id"])
    ctx.users.delete(user["_id"])
