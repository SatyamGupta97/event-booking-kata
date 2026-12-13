"""Data access for events."""
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import exists, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.errors import EventCodeAlreadyExistsError
from app.models.booking import Booking
from app.models.event import Event
from app.repositories.unique_violations import is_unique_violation


@dataclass(frozen=True)
class EventSearch:
    """Optional filters; None means "don't filter on this"."""

    name: str | None = None
    venue: str | None = None
    category: str | None = None
    starts_from: datetime | None = None
    starts_to: datetime | None = None
    min_price_cents: int | None = None
    max_price_cents: int | None = None


class EventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def search(self, filters: EventSearch, starting_after: datetime) -> list[Event]:
        query = select(Event).where(Event.starts_at > starting_after)
        if filters.name is not None:
            query = query.where(Event.name.icontains(filters.name, autoescape=True))
        if filters.venue is not None:
            query = query.where(Event.venue.icontains(filters.venue, autoescape=True))
        if filters.category is not None:
            query = query.where(Event.category == filters.category)
        if filters.starts_from is not None:
            query = query.where(Event.starts_at >= filters.starts_from)
        if filters.starts_to is not None:
            query = query.where(Event.starts_at <= filters.starts_to)
        if filters.min_price_cents is not None:
            query = query.where(Event.ticket_price_cents >= filters.min_price_cents)
        if filters.max_price_cents is not None:
            query = query.where(Event.ticket_price_cents <= filters.max_price_cents)
        return list(self._session.scalars(query.order_by(Event.starts_at)))

    def get(self, event_id: int) -> Event | None:
        return self._session.get(Event, event_id)

    def get_by_code(self, code: str) -> Event | None:
        return self._session.scalar(select(Event).where(Event.code == code))

    def add(self, event: Event) -> Event:
        """Save a new event and return it with its database-assigned id."""
        self._session.add(event)
        self._commit()
        return event

    def save(self, event: Event) -> Event:
        """Save changes to an event this session already loaded."""
        self._commit()
        return event

    def take_seats(self, event_id: int, seats: int) -> bool:
        """Remove seats only if that many are left, in one statement; no commit.

        The check and the decrement happen inside the database, so two bookings
        racing for the last seats cannot both succeed. False means too few left.
        """
        result = self._session.execute(
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= seats)
            .values(seats_available=Event.seats_available - seats)
        )
        return result.rowcount == 1

    def release_seats(self, event_id: int, seats: int) -> None:
        """Give seats back (a cancelled booking); no commit, the caller's unit of work does."""
        self._session.execute(
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
        )

    def add_seats(self, event_id: int, seats: int) -> None:
        """Increment inside the database, so it can't lose a concurrent booking's change."""
        self._session.execute(
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
        )
        self._session.commit()

    def has_bookings(self, event_id: int) -> bool:
        """Any booking at all, cancelled ones included."""
        return self._session.scalar(select(exists().where(Booking.event_id == event_id)))

    def delete(self, event: Event) -> None:
        self._session.delete(event)
        self._session.commit()

    def _commit(self) -> None:
        try:
            self._session.commit()
        except IntegrityError as error:
            # A concurrent create or update took the code after the service checked.
            self._session.rollback()
            if is_unique_violation(error, "events", "code"):
                raise EventCodeAlreadyExistsError() from error
            raise
