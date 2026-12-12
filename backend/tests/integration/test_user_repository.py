"""UserRepository against a real SQLite file, below the service layer.

The service checks for duplicates before inserting, but two concurrent
registrations can both pass that check. Only the database can close that gap.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Base
from app.domain.errors import EmailAlreadyRegisteredError
from app.models.user import User
from app.repositories.user_repository import UserRepository


@pytest.fixture
def session(database_path):
    engine = create_engine(f"sqlite:///{database_path}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def make_user(name: str, email: str) -> User:
    return User(name=name, email=email, password_hash="not-a-real-hash", role="USER")


def test_add_rejects_second_user_with_same_email_even_without_service_check(session):
    users = UserRepository(session)
    users.add(make_user("Asha Rao", "asha@example.com"))

    # Simulates the race: this insert never went through AuthService's lookup.
    with pytest.raises(EmailAlreadyRegisteredError):
        users.add(make_user("Someone Else", "asha@example.com"))


def test_add_does_not_mislabel_other_integrity_errors_as_duplicate_email(session):
    users = UserRepository(session)

    # A missing name breaks the NOT NULL constraint, not the email one. It must
    # surface as the real database error, not as "Email is already registered".
    with pytest.raises(IntegrityError, match="users.name"):
        users.add(make_user(None, "asha@example.com"))
