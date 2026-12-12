"""Authentication endpoints: HTTP concerns only (parse request, shape response)."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_auth_service, get_jwt_secret
from app.domain.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.schemas.user import LoginRequest, RegisterRequest, UserResponse
from app.security.tokens import create_access_token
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
def login(
    payload: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
    jwt_secret: str = Depends(get_jwt_secret),
) -> dict[str, str]:
    try:
        user = auth_service.login(payload.email, payload.password)
    except InvalidCredentialsError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    token = create_access_token(user.id, user.role, jwt_secret)
    return {"access_token": token, "token_type": "bearer"}
