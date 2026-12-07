"""Reads and checks an uploaded file."""
from fastapi import UploadFile

from ..core.config import Settings
from ..core.responses import ApiError

ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png")
ALLOWED_TYPES = ("image/jpeg", "image/png")


def read_upload(file: UploadFile, settings: Settings) -> bytes:
    if not (file.filename or "").lower().endswith(ALLOWED_EXTENSIONS) or file.content_type not in ALLOWED_TYPES:
        raise ApiError(415, "unsupported_file", "Only JPG, JPEG and PNG images are accepted.")
    data = file.file.read(settings.max_upload_bytes + 1)
    if len(data) > settings.max_upload_bytes:
        raise ApiError(413, "file_too_large", f"The image must be at most {settings.max_upload_mb} MB.")
    if not data:
        raise ApiError(422, "invalid_image", "The uploaded file is empty.")
    return data
