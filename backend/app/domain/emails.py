"""What counts as "the same email address"."""


def normalize_email(email: str) -> str:
    """Canonical form used for both storing and looking up emails.

    Trimmed and lowercased, so addresses differing only in case or
    surrounding whitespace belong to the same account. Register and login
    must both go through this, or users could sign up but not log in.
    """
    return email.strip().lower()
