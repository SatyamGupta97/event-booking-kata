"""Authentication business logic. Knows nothing about HTTP or SQL."""
import bcrypt

from app.domain.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import BCRYPT_MAX_PASSWORD_BYTES

# Checked against when the email is unknown, so that path also pays for one
# bcrypt comparison. Otherwise "no such user" would answer measurably faster
# than "wrong password", and response timing would reveal which emails exist.
# Same default cost as real hashes, so both comparisons take the same time.
_DUMMY_PASSWORD_HASH = bcrypt.hashpw(b"never-matches-any-real-password", bcrypt.gensalt())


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
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        return self._users.add(
            User(name=name, email=email, password_hash=password_hash, role="USER")
        )

    def login(self, email: str, password: str) -> User:
        """Return the user these credentials belong to."""
        # Registration refuses such passwords, so no account can match one; and
        # bcrypt would raise on it. Same answer for every email: leaks nothing.
        if len(password.encode("utf-8")) > BCRYPT_MAX_PASSWORD_BYTES:
            raise InvalidCredentialsError()
        user = self._users.get_by_email(email)
        if user is None:
            bcrypt.checkpw(password.encode(), _DUMMY_PASSWORD_HASH)
            raise InvalidCredentialsError()
        if not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            raise InvalidCredentialsError()
        return user
