"""Patient requests."""
from datetime import date, timedelta
from typing import Literal

from pydantic import EmailStr, Field, field_validator

from .common import PATIENT_ID_PATTERN, Strict, clean_text


class PatientFields(Strict):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=0, le=130)
    gender: Literal["female", "male", "other"] | None = None
    email: EmailStr | None = None
    examination_date: date

    @field_validator("gender", "email", mode="before")
    @classmethod
    def blank_is_none(cls, v):
        return None if v == "" else v

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        v = clean_text(v)
        if not v:
            raise ValueError("Enter the patient's name.")
        return v

    @field_validator("examination_date")
    @classmethod
    def not_future(cls, v: date) -> date:
        # One day of slack for users ahead of the server's time zone.
        if v > date.today() + timedelta(days=1):
            raise ValueError("Examination date cannot be in the future.")
        return v


class PatientIn(PatientFields):
    patient_id: str = Field(pattern=PATIENT_ID_PATTERN)
