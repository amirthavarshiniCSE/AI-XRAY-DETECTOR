"""Shared validation pieces."""
from pydantic import BaseModel, ConfigDict

PATIENT_ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]{0,39}$"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


def check_password_strength(value: str) -> str:
    if not (any(c.isalpha() for c in value) and any(c.isdigit() for c in value)):
        raise ValueError("Password must contain at least one letter and one number.")
    return value


def clean_text(value: str) -> str:
    return " ".join(value.split())
