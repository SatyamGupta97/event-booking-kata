"""All configuration, read from environment variables and validated in one place.

load_settings() runs first in create_app(), so bad configuration stops the app
before it touches the database or anything else.
"""
import os
from dataclasses import dataclass

DEFAULT_DATABASE_URL = "sqlite:///./event_booking.db"
DEFAULT_TOKEN_LIFETIME_MINUTES = 60
DEFAULT_BCRYPT_ROUNDS = 12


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
        database_url=os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL),
        jwt_secret=os.environ["JWT_SECRET"],  # Required: never sign tokens with a default.
        token_lifetime_minutes=token_lifetime_minutes,
        bcrypt_rounds=int(os.environ.get("BCRYPT_ROUNDS", str(DEFAULT_BCRYPT_ROUNDS))),
    )
