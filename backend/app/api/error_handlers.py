"""Custom exception handlers registered on the app in create_app()."""
from fastapi import Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.domain.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventAlreadyStartedError,
    EventCodeAlreadyExistsError,
    EventHasBookingsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotEnoughSeatsError,
    NotYourBookingError,
)

# The only place business errors meet HTTP: the domain itself stays framework-free.
DOMAIN_ERROR_RESPONSES: dict[type[DomainError], tuple[int, str]] = {
    EmailAlreadyRegisteredError: (status.HTTP_409_CONFLICT, "Email is already registered"),
    InvalidCredentialsError: (status.HTTP_401_UNAUTHORIZED, "Invalid email or password"),
    EventCodeAlreadyExistsError: (status.HTTP_409_CONFLICT, "Event code already exists"),
    EventHasBookingsError: (
        status.HTTP_409_CONFLICT, "Event has bookings and cannot be deleted"
    ),
    EventNotFoundError: (status.HTTP_404_NOT_FOUND, "Event not found"),
    EventAlreadyStartedError: (status.HTTP_409_CONFLICT, "Event has already started"),
    NotEnoughSeatsError: (status.HTTP_409_CONFLICT, "Not enough seats available"),
    BookingNotFoundError: (status.HTTP_404_NOT_FOUND, "Booking not found"),
    NotYourBookingError: (status.HTTP_403_FORBIDDEN, "You can only cancel your own bookings"),
    BookingAlreadyCancelledError: (status.HTTP_409_CONFLICT, "Booking is already cancelled"),
}


async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    """Turn a DomainError raised anywhere below the routers into {"detail": ...}."""
    mapped = DOMAIN_ERROR_RESPONSES.get(type(exc))
    if mapped is None:
        raise exc  # Unmapped error is a programming mistake: surface it as a 500.
    status_code, detail = mapped
    return JSONResponse(status_code=status_code, content={"detail": detail})


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Same 422 {"detail": [...]} shape as FastAPI's default, minus each error's "input".

    The default handler echoes the rejected value back, which for a password
    means sending it into logs, proxies and error monitoring. Clients only need
    "loc" and "msg" to show the error next to the right field.
    """
    errors = [
        {key: value for key, value in error.items() if key != "input"} for error in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": jsonable_encoder(errors)},
    )
