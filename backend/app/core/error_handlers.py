"""Turns every exception into the standard error shape."""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from .responses import ApiError, error_response

log = logging.getLogger("chestvision")


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(_: Request, exc: ApiError):
        return error_response(exc.status, exc.code, exc.message, exc.details)

    @app.exception_handler(HTTPException)
    async def http_error(_: Request, exc: HTTPException):
        return error_response(exc.status_code, "http_error", str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        # Never echo submitted values back (they can be passwords or patient data).
        details = [
            {"field": ".".join(str(p) for p in e["loc"][1:]), "message": e["msg"].removeprefix("Value error, ")}
            for e in exc.errors()
        ]
        return error_response(422, "validation_error", "Please correct the highlighted fields.", details)

    @app.exception_handler(Exception)
    async def unexpected(_: Request, exc: Exception):
        log.error("Unhandled %s", type(exc).__name__)  # message may contain patient data
        return error_response(500, "internal_error", "An unexpected error occurred.")
