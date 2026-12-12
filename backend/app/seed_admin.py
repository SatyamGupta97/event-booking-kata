"""Create the admin account from environment variables.

    python -m app.seed_admin

Needs DATABASE_URL and ADMIN_NAME / ADMIN_EMAIL / ADMIN_PASSWORD, but not
JWT_SECRET: it can run from a laptop against the hosted database. Unlike the
app, DATABASE_URL has no local default here, so a forgotten URL fails loudly
instead of seeding a local SQLite file.
"""
import os
import sys

from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import load_bcrypt_rounds
from app.db import Base
from app.domain.errors import EmailBelongsToRegularUserError
from app.models import user  # noqa: F401  (registers the table on Base.metadata)
from app.repositories.user_repository import UserRepository
from app.schemas.user import RegisterRequest
from app.security.passwords import PasswordHasher
from app.services.auth_service import AuthService


def main() -> None:
    # Configuration and input first, as in create_app: bad values stop us before
    # any side effects.
    database_url = require_env("DATABASE_URL")  # No local fallback: see the docstring.
    bcrypt_rounds = load_bcrypt_rounds()
    admin = read_admin_details()

    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    hasher = PasswordHasher(bcrypt_rounds)
    with Session(engine) as session:
        try:
            result = AuthService(UserRepository(session), hasher).ensure_admin(
                admin.name, admin.email, admin.password
            )
        except EmailBelongsToRegularUserError:
            print(
                f"{admin.email} belongs to a regular user; refusing to make it an admin.\n"
                "Set ADMIN_EMAIL to an address that is not registered.",
                file=sys.stderr,
            )
            sys.exit(1)
        # Inside the session: the commit expired the user's attributes, and
        # reading them reloads from the database, which needs the session open.
        if result.created:
            print(f"Admin created: {result.user.email}")
        else:
            print(f"Admin already exists, password not changed: {result.user.email}")


def read_admin_details() -> RegisterRequest:
    """The admin's details, checked with the same rules as registration."""
    try:
        return RegisterRequest(
            name=require_env("ADMIN_NAME"),
            email=require_env("ADMIN_EMAIL"),
            password=require_env("ADMIN_PASSWORD"),
        )
    except ValidationError as error:
        print("Invalid admin details:", file=sys.stderr)
        for problem in error.errors():
            field = ".".join(str(part) for part in problem["loc"])
            print(f"  {field}: {problem['msg']}", file=sys.stderr)
        sys.exit(1)


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if value is None:
        print(f"{name} is not set", file=sys.stderr)
        sys.exit(1)
    return value


if __name__ == "__main__":
    main()
