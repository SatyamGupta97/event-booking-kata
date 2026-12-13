"""Data access for bookings. Never commits: BookingUnitOfWork does, once per booking."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.domain.booking_status import BookingStatus
from app.models.booking import Booking


class BookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, booking_id: int) -> Booking | None:
        return self._session.get(Booking, booking_id)

    def mark_cancelled(self, booking_id: int) -> bool:
        """CONFIRMED -> CANCELLED in one statement; no commit.

        False means it was not CONFIRMED any more, e.g. a concurrent cancel won,
        so the caller must not hand the seats back a second time.
        """
        result = self._session.execute(
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == BookingStatus.CONFIRMED)
            .values(status=BookingStatus.CANCELLED)
        )
        return result.rowcount == 1

    def list_for_user(self, user_id: int) -> list[Booking]:
        """Newest first; the id breaks ties between bookings made in the same instant."""
        query = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .options(joinedload(Booking.event))  # One query, not one per booking.
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self._session.scalars(query))

    def add(self, booking: Booking) -> Booking:
        self._session.add(booking)
        return booking
