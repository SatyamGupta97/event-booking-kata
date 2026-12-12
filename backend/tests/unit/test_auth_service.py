"""Unit tests for AuthService, called directly without HTTP or a database.

These cover rules that the HTTP layer can mask: for example, EmailStr already
trims whitespace on the API path, but other callers (like the admin seed
script) reach AuthService without going through that schema.
"""
from app.models.user import User
from app.services.auth_service import AuthService


class FakeUserRepository:
    """In-memory stand-in for UserRepository, enough for service-level tests."""

    def __init__(self) -> None:
        self.users: list[User] = []

    def get_by_email(self, email: str) -> User | None:
        return next((user for user in self.users if user.email == email), None)

    def add(self, user: User) -> User:
        user.id = len(self.users) + 1
        self.users.append(user)
        return user


def test_register_trims_surrounding_whitespace_from_email():
    service = AuthService(FakeUserRepository())

    user = service.register("Asha Rao", "  asha@example.com \t", "s3cret-pass")

    assert user.email == "asha@example.com"
