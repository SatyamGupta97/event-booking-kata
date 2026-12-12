"""Request/response shapes for user-facing endpoints.

Keeping input and output models separate means the password can only ever
travel inward: UserResponse has no field that could carry it back out.
"""
from pydantic import BaseModel


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
