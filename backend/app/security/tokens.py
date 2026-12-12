"""Issuing JWT access tokens."""
import jwt

ALGORITHM = "HS256"


def create_access_token(user_id: int, role: str, secret: str) -> str:
    # "sub" must be a string per the JWT spec.
    return jwt.encode({"sub": str(user_id), "role": role}, secret, algorithm=ALGORITHM)
