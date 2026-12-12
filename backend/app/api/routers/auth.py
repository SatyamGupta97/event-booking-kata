"""Authentication endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, status

from app.schemas.user import RegisterRequest, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def register(payload: RegisterRequest) -> UserResponse:
    return UserResponse(id=1, name=payload.name, email=payload.email, role="USER")
