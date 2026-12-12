"""The roles a user can have."""
from enum import StrEnum


class Role(StrEnum):
    """StrEnum members are real strings (Role.ADMIN == "ADMIN"), so the values
    stored in the database and carried in tokens are unchanged."""

    USER = "USER"
    ADMIN = "ADMIN"
