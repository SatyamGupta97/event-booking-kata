"""Issuing and verifying JWT access tokens."""
import jwt

ALGORITHM = "HS256"


def create_access_token(user_id: int, role: str, secret: str) -> str:
    # "sub" must be a string per the JWT spec.
    return jwt.encode({"sub": str(user_id), "role": role}, secret, algorithm=ALGORITHM)


def decode_access_token(token: str, secret: str) -> dict:
    """Return the token's claims; raise jwt.InvalidTokenError if it is not one we signed.

    Pinning algorithms to ours rejects "alg: none" and algorithm-swap tricks.
    """
    return jwt.decode(token, secret, algorithms=[ALGORITHM])
