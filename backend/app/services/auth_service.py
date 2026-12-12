"""Authentication business logic. Knows nothing about HTTP or SQL."""
from typing import NamedTuple

from app.domain.emails import normalize_email
from app.domain.errors import (
    EmailAlreadyRegisteredError,
    EmailBelongsToRegularUserError,
    InvalidCredentialsError,
)
from app.domain.roles import Role
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.security.passwords import PasswordHasher, exceeds_bcrypt_limit


class EnsureAdminResult(NamedTuple):
    user: User
    created: bool  # False when the admin already existed and was left unchanged


class AuthService:
    def __init__(self, users: UserRepository, hasher: PasswordHasher) -> None:
        self._users = users
        self._hasher = hasher

    def register(self, name: str, email: str, password: str) -> User:
        """Create a regular (non-admin) user, storing only a hash of the password."""
        email = normalize_email(email)
        if self._users.get_by_email(email) is not None:
            raise EmailAlreadyRegisteredError()
        return self._add_user(name, email, password, Role.USER)

    def ensure_admin(self, name: str, email: str, password: str) -> EnsureAdminResult:
        """Create the admin account if it does not exist yet. Used by the seed script.

        Callers validate input first (the seed script uses RegisterRequest, as the
        router does); this method trusts it. An existing admin is returned untouched,
        password included; an existing regular user is refused, never promoted.
        """
        email = normalize_email(email)
        existing = self._users.get_by_email(email)
        if existing is not None:
            if existing.role != Role.ADMIN:
                raise EmailBelongsToRegularUserError()
            return EnsureAdminResult(existing, created=False)
        return EnsureAdminResult(self._add_user(name, email, password, Role.ADMIN), created=True)

    def login(self, email: str, password: str) -> User:
        """Return the user these credentials belong to."""
        # Registration refuses such passwords, so no account can match one; and
        # bcrypt would raise on it. Same answer for every email: leaks nothing.
        if exceeds_bcrypt_limit(password):
            raise InvalidCredentialsError()
        email = normalize_email(email)
        user = self._users.get_by_email(email)
        if user is None:
            self._hasher.spend_equal_time_on_unknown_user(password)
            raise InvalidCredentialsError()
        if not self._hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError()
        return user

    def _add_user(self, name: str, email: str, password: str, role: Role) -> User:
        """Store a new account, keeping only a hash of the password."""
        return self._users.add(
            User(name=name, email=email, password_hash=self._hasher.hash(password), role=role)
        )
