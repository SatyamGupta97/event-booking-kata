"""Everything bcrypt: hashing, verifying, its 72-byte limit and timing safety.

Keeping bcrypt behind these functions means services and schemas share one
definition of the rules instead of each re-implementing byte counting.
"""
import bcrypt

# bcrypt only hashes the first 72 bytes and bcrypt>=5 refuses anything longer.
BCRYPT_MAX_PASSWORD_BYTES = 72

# Checked against when the email is unknown, so that path also pays for one
# bcrypt comparison. Otherwise "no such user" would answer measurably faster
# than "wrong password", and response timing would reveal which emails exist.
# Same default cost as real hashes, so both comparisons take the same time.
_DUMMY_PASSWORD_HASH = bcrypt.hashpw(b"never-matches-any-real-password", bcrypt.gensalt())


def exceeds_bcrypt_limit(password: str) -> bool:
    # Measured in UTF-8 bytes, not characters: one emoji is 4 bytes.
    return len(password.encode("utf-8")) > BCRYPT_MAX_PASSWORD_BYTES


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def spend_equal_time_on_unknown_user(password: str) -> None:
    """Run one throwaway bcrypt check so an unknown email costs the same as a wrong password."""
    bcrypt.checkpw(password.encode(), _DUMMY_PASSWORD_HASH)
