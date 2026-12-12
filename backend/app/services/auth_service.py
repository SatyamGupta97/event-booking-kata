"""Authentication business logic. Knows nothing about HTTP or SQL."""
from app.domain.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.security.passwords import (
    exceeds_bcrypt_limit,
    hash_password,
    spend_equal_time_on_unknown_user,
    verify_password,
)


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def register(self, name: str, email: str, password: str) -> User:
        """Create a regular (non-admin) user, storing only a hash of the password.

        Emails are trimmed and lowercased before lookup and storage, so
        addresses differing only in case or surrounding whitespace count as
        the same account.
        """
        email = email.strip().lower()
        if self._users.get_by_email(email) is not None:
            raise EmailAlreadyRegisteredError()
        return self._users.add(
            User(name=name, email=email, password_hash=hash_password(password), role="USER")
        )

    def login(self, email: str, password: str) -> User:
        """Return the user these credentials belong to."""
        # Registration refuses such passwords, so no account can match one; and
        # bcrypt would raise on it. Same answer for every email: leaks nothing.
        if exceeds_bcrypt_limit(password):
            raise InvalidCredentialsError()
        email = email.strip().lower()
        user = self._users.get_by_email(email)
        if user is None:
            spend_equal_time_on_unknown_user(password)
            raise InvalidCredentialsError()
        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()
        return user
