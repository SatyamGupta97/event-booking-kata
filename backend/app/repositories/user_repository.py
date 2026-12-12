"""Data access for users. The only layer that talks to the database."""
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> User:
        """Save a new user and return it with its database-assigned id."""
        self._session.add(user)
        self._session.commit()
        return user
