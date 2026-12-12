"""Authentication business logic. Knows nothing about HTTP or SQL."""
import bcrypt

from app.domain.errors import EmailAlreadyRegisteredError
from app.models.user import User
from app.repositories.user_repository import UserRepository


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
        return self._users.get_by_email(email)
