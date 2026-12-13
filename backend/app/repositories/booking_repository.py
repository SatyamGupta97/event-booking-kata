"""Data access for bookings. Never commits: BookingUnitOfWork does, once per booking."""
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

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
