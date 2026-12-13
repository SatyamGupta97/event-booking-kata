"""Business-rule errors raised by services.

Services raise these instead of HTTP exceptions so they stay independent of
the web layer. app/api/error_handlers.py maps each one to an HTTP response.
"""


class DomainError(Exception):
    """Base class for every business-rule error."""


class BookingAlreadyCancelledError(DomainError):
    """Raised when cancelling a booking that is already cancelled."""


class BookingNotFoundError(DomainError):
    """Raised when no booking has the given id."""


class NotYourBookingError(DomainError):
    """Raised when someone other than the booking's owner tries to cancel it."""


class EmailAlreadyRegisteredError(DomainError):
    """Raised when registering with an email that already belongs to a user."""


class InvalidCredentialsError(DomainError):
    """Raised when login credentials do not match a user."""


class EventCodeAlreadyExistsError(DomainError):
    """Raised when creating or updating an event to a code another event already has."""


class EventHasBookingsError(DomainError):
    """Raised when deleting an event that has any booking, even a cancelled one."""


class EventNotFoundError(DomainError):
    """Raised when no event has the given id."""


class EventAlreadyStartedError(DomainError):
    """Raised when booking (or cancelling for) an event that has already started."""


class NotEnoughSeatsError(DomainError):
    """Raised when a booking asks for more tickets than the event has seats left."""


class EmailBelongsToRegularUserError(Exception):
    """Raised when the admin seed names an email that a regular user already has.

    Not a DomainError on purpose: only the seed script raises it, never an API
    route, so it needs no HTTP mapping.
    """
