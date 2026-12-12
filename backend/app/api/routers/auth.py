"""Authentication endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_auth_service
from app.domain.errors import EmailAlreadyRegisteredError
from app.schemas.user import RegisterRequest, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def register(
    payload: RegisterRequest, auth_service: AuthService = Depends(get_auth_service)
) -> UserResponse:
    try:
        user = auth_service.register(payload.name, payload.email, payload.password)
    except EmailAlreadyRegisteredError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email is already registered")
    return UserResponse.model_validate(user)


@router.post("/login")
def login() -> dict[str, str]:
    return {"access_token": "header.payload.signature", "token_type": "bearer"}
