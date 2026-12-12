"""Create the admin account from environment variables.

    python -m app.seed_admin

Needs DATABASE_URL and ADMIN_NAME / ADMIN_EMAIL / ADMIN_PASSWORD, but not
JWT_SECRET: it can run from a laptop against the hosted database.
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import load_bcrypt_rounds, load_database_url
from app.db import Base
from app.models import user  # noqa: F401  (registers the table on Base.metadata)
from app.repositories.user_repository import UserRepository
from app.security.passwords import PasswordHasher
from app.services.auth_service import AuthService


def main() -> None:
    # Configuration first, as in create_app: bad values stop us before any side effects.
    database_url = load_database_url()
    bcrypt_rounds = load_bcrypt_rounds()

    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    hasher = PasswordHasher(bcrypt_rounds)
    with Session(engine) as session:
        result = AuthService(UserRepository(session), hasher).ensure_admin(
            os.environ["ADMIN_NAME"], os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"]
        )
        # Inside the session: the commit expired the user's attributes, and
        # reading them reloads from the database, which needs the session open.
        if result.created:
            print(f"Admin created: {result.user.email}")
        else:
            print(f"Admin already exists, password not changed: {result.user.email}")


if __name__ == "__main__":
    main()
