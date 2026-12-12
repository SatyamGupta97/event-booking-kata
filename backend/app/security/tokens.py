"""Issuing and verifying JWT access tokens."""
from datetime import datetime, timedelta, timezone

import jwt

ALGORITHM = "HS256"


def create_access_token(user_id: int, role: str, secret: str, lifetime_minutes: int) -> str:
    issued_at = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),  # "sub" must be a string per the JWT spec.
        "role": role,
        "iat": issued_at,
        "exp": issued_at + timedelta(minutes=lifetime_minutes),
    }
    return jwt.encode(claims, secret, algorithm=ALGORITHM)


def decode_access_token(token: str, secret: str) -> dict:
    """Return the token's claims; raise jwt.InvalidTokenError if it is not one we signed.

    Pinning algorithms to ours rejects "alg: none" and algorithm-swap tricks.
    """
    return jwt.decode(token, secret, algorithms=[ALGORITHM])
