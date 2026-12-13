"""Data access for users. The only layer that talks to the database."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.errors import EmailAlreadyRegisteredError
from app.models.user import User
from app.repositories.unique_violations import is_unique_violation


class UserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_email(self, email: str) -> User | None:
        return self._session.scalar(select(User).where(User.email == email))

    def add(self, user: User) -> User:
        """Save a new user and return it with its database-assigned id."""
        self._session.add(user)
        try:
            self._session.commit()
        except IntegrityError as error:
            # Rollback leaves the session usable after the failed commit.
            self._session.rollback()
            # Only the email constraint means "already registered"; any other
            # integrity failure is a real bug and must surface unchanged.
            if is_unique_violation(error, "users", "email"):
                raise EmailAlreadyRegisteredError() from error
            raise
        return user
