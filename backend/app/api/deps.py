"""Request dependencies: service context, authenticated user and paging."""
from dataclasses import dataclass

import jwt
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import Depends, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ..core.responses import ApiError
from ..core.security import decode_token
from ..services.context import Context

bearer = HTTPBearer(auto_error=False)


def get_context(request: Request) -> Context:
    state = request.app.state
    return Context(db=state.db, settings=state.settings, storage=state.storage, model=state.model)


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                 ctx: Context = Depends(get_context)) -> dict:
    unauthorized = ApiError(401, "unauthorized", "Please sign in to continue.")
    if credentials is None:
        raise unauthorized
    try:
        payload = decode_token(credentials.credentials, ctx.settings.jwt_secret)
        user = ctx.users.by_id(ObjectId(payload["sub"]))
    except (jwt.PyJWTError, InvalidId, TypeError):
        raise unauthorized
    if user is None or user.get("token_version", 0) != payload["ver"]:
        raise unauthorized
    return user


@dataclass
class Page:
    number: int
    size: int


def paging(page: int = Query(1, ge=1, le=100000), page_size: int = Query(20, ge=1, le=200)) -> Page:
    return Page(page, page_size)
