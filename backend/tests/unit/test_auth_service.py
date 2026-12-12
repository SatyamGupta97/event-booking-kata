"""Unit tests for AuthService, called directly without HTTP or a database.

These cover rules that the HTTP layer can mask: for example, EmailStr already
trims whitespace on the API path, but other callers (like the admin seed
script) reach AuthService without going through that schema.
"""
from unittest.mock import Mock

import pytest

from app.domain.errors import EmailBelongsToRegularUserError, InvalidCredentialsError
from app.domain.roles import Role
from app.models.user import User
from app.security.passwords import PasswordHasher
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
    service = AuthService(FakeUserRepository(), PasswordHasher(rounds=4))

    user = service.register("Asha Rao", "  asha@example.com \t", "s3cret-pass")

    assert user.email == "asha@example.com"


def test_login_with_unknown_email_still_runs_exactly_one_bcrypt_check(monkeypatch):
    # Without this check, "no such user" answers faster than "wrong password",
    # and response timing would reveal which emails are registered.
    checkpw = Mock(return_value=False)
    monkeypatch.setattr("app.security.passwords.bcrypt.checkpw", checkpw)
    service = AuthService(FakeUserRepository(), PasswordHasher(rounds=4))

    with pytest.raises(InvalidCredentialsError):
        service.login("nobody@example.com", "any-password")

    checkpw.assert_called_once()


def test_ensure_admin_creates_an_admin_when_the_email_is_not_registered():
    users = FakeUserRepository()
    hasher = PasswordHasher(rounds=4)
    service = AuthService(users, hasher)

    service.ensure_admin("Site Admin", "admin@example.com", "admin-pass-123")

    [admin] = users.users
    assert (admin.name, admin.email, admin.role) == ("Site Admin", "admin@example.com", Role.ADMIN)
    assert hasher.verify("admin-pass-123", admin.password_hash)


def test_ensure_admin_does_nothing_when_that_admin_already_exists():
    # The seed script may run on every deploy, so a second run must be harmless.
    users = FakeUserRepository()
    service = AuthService(users, PasswordHasher(rounds=4))
    service.ensure_admin("Site Admin", "admin@example.com", "admin-pass-123")

    service.ensure_admin("Site Admin", "admin@example.com", "admin-pass-123")

    assert [user.email for user in users.users] == ["admin@example.com"]


def test_ensure_admin_refuses_to_promote_an_existing_regular_user():
    # Silently returning the user would let the seed "succeed" with no admin at all;
    # silently promoting them would hand admin rights to whoever registered first.
    users = FakeUserRepository()
    service = AuthService(users, PasswordHasher(rounds=4))
    service.register("Member", "member@example.com", "member-pass-123")

    with pytest.raises(EmailBelongsToRegularUserError):
        service.ensure_admin("Site Admin", "member@example.com", "admin-pass-123")

    [user] = users.users
    assert user.role == Role.USER


def test_ensure_admin_stores_the_email_trimmed_and_lowercased():
    # ADMIN_EMAIL comes from an env var, not through the API schema. Login looks
    # emails up normalized, so a stored "Admin@Example.com " could never log in.
    users = FakeUserRepository()
    service = AuthService(users, PasswordHasher(rounds=4))

    service.ensure_admin("Site Admin", "  Admin@Example.com \t", "admin-pass-123")

    [admin] = users.users
    assert admin.email == "admin@example.com"


def test_ensure_admin_rerun_with_differently_written_email_does_nothing():
    users = FakeUserRepository()
    service = AuthService(users, PasswordHasher(rounds=4))
    service.ensure_admin("Site Admin", "admin@example.com", "admin-pass-123")

    service.ensure_admin("Site Admin", "  ADMIN@Example.com ", "admin-pass-123")

    assert [user.email for user in users.users] == ["admin@example.com"]


def test_ensure_admin_rerun_with_a_different_password_leaves_the_password_unchanged():
    # Rotating ADMIN_PASSWORD must not silently change a live admin's password;
    # the seed script reports this case instead.
    users = FakeUserRepository()
    hasher = PasswordHasher(rounds=4)
    service = AuthService(users, hasher)
    service.ensure_admin("Site Admin", "admin@example.com", "admin-pass-123")

    service.ensure_admin("Site Admin", "admin@example.com", "rotated-pass-456")

    [admin] = users.users
    assert hasher.verify("admin-pass-123", admin.password_hash)
    assert not hasher.verify("rotated-pass-456", admin.password_hash)


def test_ensure_admin_reports_whether_it_created_the_admin():
    # The seed script needs this to tell "created" apart from "already exists,
    # password not changed".
    service = AuthService(FakeUserRepository(), PasswordHasher(rounds=4))

    admin_details = ("Site Admin", "admin@example.com", "admin-pass-123")

    first_admin, first_created = service.ensure_admin(*admin_details)
    rerun_admin, rerun_created = service.ensure_admin(*admin_details)

    assert (first_created, rerun_created) == (True, False)
    assert rerun_admin is first_admin
