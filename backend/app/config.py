"""All configuration, read from environment variables and validated in one place.

load_settings() runs first in create_app(), so bad configuration stops the app
before it touches the database or anything else.
"""
import os
from dataclasses import dataclass

DEFAULT_DATABASE_URL = "sqlite:///./event_booking.db"
DEFAULT_TOKEN_LIFETIME_MINUTES = 60
DEFAULT_BCRYPT_ROUNDS = 12
# bcrypt refuses below 4; above 16 each hash takes seconds (31 would take a day).
MIN_BCRYPT_ROUNDS, MAX_BCRYPT_ROUNDS = 4, 16


@dataclass(frozen=True)
class Settings:
    database_url: str
    jwt_secret: str
    token_lifetime_minutes: int
    bcrypt_rounds: int


def load_settings() -> Settings:
    token_lifetime_minutes = int(
        os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", str(DEFAULT_TOKEN_LIFETIME_MINUTES))
    )
    if token_lifetime_minutes <= 0:
        # Otherwise every token the app issued would already be expired.
        raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be greater than 0")

    return Settings(
        database_url=load_database_url(),
        jwt_secret=os.environ["JWT_SECRET"],  # Required: never sign tokens with a default.
        token_lifetime_minutes=token_lifetime_minutes,
        bcrypt_rounds=load_bcrypt_rounds(),
    )


# The two settings the admin seed script shares with the app. The script calls
# these directly rather than load_settings(), which would demand JWT_SECRET.


def load_database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


def load_bcrypt_rounds() -> int:
    bcrypt_rounds = int(os.environ.get("BCRYPT_ROUNDS", str(DEFAULT_BCRYPT_ROUNDS)))
    if not MIN_BCRYPT_ROUNDS <= bcrypt_rounds <= MAX_BCRYPT_ROUNDS:
        raise ValueError(
            f"BCRYPT_ROUNDS must be between {MIN_BCRYPT_ROUNDS} and {MAX_BCRYPT_ROUNDS}"
        )
    return bcrypt_rounds
