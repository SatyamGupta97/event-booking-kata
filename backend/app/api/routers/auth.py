"""Authentication endpoints: HTTP concerns only (parse request, shape response)."""
import bcrypt
from fastapi import APIRouter, Request, status

from app.models.user import User
from app.schemas.user import RegisterRequest, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def register(payload: RegisterRequest, request: Request) -> UserResponse:
    password_hash = bcrypt.hashpw(payload.password.encode(), bcrypt.gensalt()).decode()
    with request.app.state.session_factory() as session:
        user = User(name=payload.name, email=payload.email, password_hash=password_hash, role="USER")
        session.add(user)
        session.commit()
        return UserResponse(id=user.id, name=user.name, email=user.email, role=user.role)
