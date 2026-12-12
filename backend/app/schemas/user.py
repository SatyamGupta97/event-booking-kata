"""Request/response shapes for user-facing endpoints.

Keeping input and output models separate means the password can only ever
travel inward: UserResponse has no field that could carry it back out.
"""
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    # Allows building the response straight from a SQLAlchemy User object.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str
