"""Booking business logic. Knows nothing about HTTP or SQL."""
from datetime import UTC, datetime

from app.domain.booking_status import BookingStatus
from app.domain.clock import Clock
from app.domain.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventNotFoundError,
    NotEnoughSeatsError,
    NotYourBookingError,
)
from app.models.booking import Booking
from app.repositories.unit_of_work import BookingUnitOfWork


class BookingService:
    def __init__(self, uow: BookingUnitOfWork, clock: Clock) -> None:
        self._uow = uow
        self._clock = clock

    def list_mine(self, user_id: int) -> list[Booking]:
        return self._uow.bookings.list_for_user(user_id)

    def cancel(self, user_id: int, booking_id: int) -> Booking:
        booking = self._uow.bookings.get(booking_id)
        if booking is None:
            raise BookingNotFoundError()
        if booking.user_id != user_id:
            raise NotYourBookingError()  # Admins included: only the owner may cancel.
        if booking.status == BookingStatus.CANCELLED:
            raise BookingAlreadyCancelledError()
        if booking.event.starts_at <= self._clock():
            raise EventAlreadyStartedError()
        if not self._uow.bookings.mark_cancelled(booking_id):
            # A concurrent cancel won between our read and this update.
            raise BookingAlreadyCancelledError()
        self._uow.events.release_seats(booking.event_id, booking.tickets)
        self._uow.commit()  # Status and seats change together, or not at all.
        return booking

    def book(self, user_id: int, event_id: int, tickets: int) -> Booking:
        now = datetime.now(UTC)
        event = self._uow.events.get(event_id)
        if event is None:
            raise EventNotFoundError()
        if event.starts_at <= now:
            raise EventAlreadyStartedError()
        if not self._uow.events.take_seats(event_id, tickets):
            raise NotEnoughSeatsError()  # Nothing was changed, so nothing to undo.
        booking = self._uow.bookings.add(
            Booking(
                user_id=user_id,
                event_id=event_id,
                tickets=tickets,
                total_price_cents=event.ticket_price_cents * tickets,
                status=BookingStatus.CONFIRMED,
                booked_at=now,
            )
        )
        self._uow.commit()
        return booking
