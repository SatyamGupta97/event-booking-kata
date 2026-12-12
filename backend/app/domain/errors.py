"""Business-rule errors raised by services.

Services raise these instead of HTTP exceptions so they stay independent of
the web layer; routers translate them into HTTP status codes.
"""


class EmailAlreadyRegisteredError(Exception):
    """Raised when registering with an email that already belongs to a user."""
