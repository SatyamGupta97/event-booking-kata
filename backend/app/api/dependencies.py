"""FastAPI dependency providers: how each request gets its session and services.

Routers ask for a service via Depends(...); this module decides how it is built.
Tests can swap any of these with app.dependency_overrides.
"""
from collections.abc import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def get_session(request: Request) -> Iterator[Session]:
    """One database session per request, always closed afterwards."""
    with request.app.state.session_factory() as session:
        yield session


def get_jwt_secret(request: Request) -> str:
    return request.app.state.jwt_secret


def get_auth_service(session: Session = Depends(get_session)) -> AuthService:
    return AuthService(UserRepository(session))
