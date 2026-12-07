"""Rejects oversized uploads before the multipart body is parsed."""
from fastapi import FastAPI, Request

from ..core.responses import error_response


def add_upload_limit(app: FastAPI, max_bytes: int, max_mb: int) -> None:
    @app.middleware("http")
    async def upload_limit(request: Request, call_next):
        if request.method == "POST" and request.url.path == "/api/predict":
            length = request.headers.get("content-length", "")
            if not length.isdigit():
                return error_response(411, "length_required", "Content-Length header is required.")
            if int(length) > max_bytes + 64 * 1024:  # multipart overhead
                return error_response(413, "file_too_large", f"The image must be at most {max_mb} MB.")
        return await call_next(request)
