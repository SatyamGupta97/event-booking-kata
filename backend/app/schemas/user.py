"""Request/response shapes for user-facing endpoints.

Keeping input and output models separate means the password can only ever
travel inward: UserResponse has no field that could carry it back out.
"""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

# bcrypt only hashes the first 72 bytes and bcrypt>=5 refuses anything longer.
BCRYPT_MAX_PASSWORD_BYTES = 72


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
        # Measured in UTF-8 bytes, not characters: one emoji is 4 bytes.
        if len(password.encode("utf-8")) > BCRYPT_MAX_PASSWORD_BYTES:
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
