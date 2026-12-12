"""Request/response shapes for user-facing endpoints.

Keeping input and output models separate means the password can only ever
travel inward: UserResponse has no field that could carry it back out.
"""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

from app.security.passwords import BCRYPT_MAX_PASSWORD_BYTES, exceeds_bcrypt_limit


class RegisterRequest(BaseModel):
    # Allowlist: any field not declared here (e.g. "role") is rejected with 422
    # rather than silently dropped, so self-promotion attempts are visible.
    model_config = ConfigDict(extra="forbid")

    # Trimmed first, then must be non-empty: rejects "", "   " and "\t\n".
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt_limit(cls, password: str) -> str:
        if exceeds_bcrypt_limit(password):
            raise ValueError(f"Password must be at most {BCRYPT_MAX_PASSWORD_BYTES} bytes")
        return password


class LoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    # Allows building the response straight from a SQLAlchemy User object.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str
