"""One transaction across repositories: taking seats and saving the booking
commit together, or not at all."""
from sqlalchemy.orm import Session

from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository


class BookingUnitOfWork:
    def __init__(self, session: Session) -> None:
        self._session = session
        self.events = EventRepository(session)
        self.bookings = BookingRepository(session)

    def commit(self) -> None:
        self._session.commit()
