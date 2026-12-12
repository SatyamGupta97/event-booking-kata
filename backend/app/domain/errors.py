"""Business-rule errors raised by services.

Services raise these instead of HTTP exceptions so they stay independent of
the web layer. app/api/error_handlers.py maps each one to an HTTP response.
"""


class DomainError(Exception):
    """Base class for every business-rule error."""


class EmailAlreadyRegisteredError(DomainError):
    """Raised when registering with an email that already belongs to a user."""


class InvalidCredentialsError(DomainError):
    """Raised when login credentials do not match a user."""
