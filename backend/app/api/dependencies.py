"""FastAPI dependency providers: how each request gets its session and services.

Routers ask for a service via Depends(...); this module decides how it is built.
Tests can swap any of these with app.dependency_overrides.
"""
from collections.abc import Iterator
from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import Settings
from app.domain.clock import Clock
from app.domain.roles import Role
from app.repositories.event_repository import EventRepository
from app.repositories.unit_of_work import BookingUnitOfWork
from app.repositories.user_repository import UserRepository
from app.security.passwords import PasswordHasher
from app.security.tokens import decode_access_token
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
from app.services.event_service import EventService


def get_session(request: Request) -> Iterator[Session]:
    """One database session per request, always closed afterwards."""
    with request.app.state.session_factory() as session:
        yield session


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_password_hasher(request: Request) -> PasswordHasher:
    return request.app.state.password_hasher


def get_auth_service(
    session: Session = Depends(get_session),
    hasher: PasswordHasher = Depends(get_password_hasher),
) -> AuthService:
    return AuthService(UserRepository(session), hasher)


def get_event_service(session: Session = Depends(get_session)) -> EventService:
    return EventService(EventRepository(session))


def get_clock(request: Request) -> Clock:
    return request.app.state.clock


def get_booking_service(
    session: Session = Depends(get_session), clock: Clock = Depends(get_clock)
) -> BookingService:
    return BookingService(BookingUnitOfWork(session), clock)


@dataclass(frozen=True)
class CurrentUser:
    """Who is making the request, as stated by their verified token."""

    id: int
    role: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    settings: Settings = Depends(get_settings),
) -> CurrentUser:
    """Require a valid token. HTTPBearer handles a missing one; this rejects bad ones.

    The role comes from the token rather than a database lookup (no query per
    request). Trade-off: a role change would only apply to newly issued tokens.
    """
    try:
        claims = decode_access_token(credentials.credentials, settings.jwt_secret)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return CurrentUser(id=int(claims["sub"]), role=claims["role"])


def require_admin(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    """Require a valid token (401 otherwise) whose role is ADMIN (403 otherwise)."""
    if user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin access required")
    return user
