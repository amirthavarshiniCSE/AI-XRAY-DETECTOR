"""Registration, login and account requests."""
from pydantic import EmailStr, Field, field_validator, model_validator

from .common import Strict, check_password_strength, clean_text


class ProfileIn(Strict):
    name: str = Field(min_length=2, max_length=100)

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        v = clean_text(v)
        if len(v) < 2:
            raise ValueError("Enter your full name.")
        return v


class RegisterIn(ProfileIn):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(max_length=128)

    _strength = field_validator("password")(check_password_strength)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class LoginIn(Strict):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ChangePasswordIn(Strict):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(max_length=128)

    _strength = field_validator("new_password")(check_password_strength)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class DeleteAccountIn(Strict):
    password: str = Field(min_length=1, max_length=128)
