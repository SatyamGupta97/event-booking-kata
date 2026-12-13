"""Event business logic. Knows nothing about HTTP or SQL."""
from datetime import UTC, datetime

from app.domain.errors import (
    EventCodeAlreadyExistsError,
    EventHasBookingsError,
    EventNotFoundError,
)
from app.models.event import Event
from app.repositories.event_repository import EventRepository, EventSearch


class EventService:
    def __init__(self, events: EventRepository) -> None:
        self._events = events

    def list_upcoming(self) -> list[Event]:
        return self.search(EventSearch())  # The list is a search with no filters.

    def search(self, filters: EventSearch) -> list[Event]:
        return self._events.search(filters, starting_after=datetime.now(UTC))

    def create(self, event: Event) -> Event:
        if self._events.get_by_code(event.code) is not None:
            raise EventCodeAlreadyExistsError()
        return self._events.add(event)

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self._existing(event_id)
        self._events.add_seats(event_id, seats)
        return event  # Reloaded on access: the commit expired its old seat count.

    def delete(self, event_id: int) -> None:
        event = self._existing(event_id)
        if self._events.has_bookings(event_id):
            raise EventHasBookingsError()  # Keeps booking history intact.
        self._events.delete(event)

    def update(self, event_id: int, details: dict) -> Event:
        """Replace an event's editable fields; seats are never touched here."""
        event = self._existing(event_id)
        holder = self._events.get_by_code(details["code"])
        if holder is not None and holder.id != event.id:  # Its own code is no conflict.
            raise EventCodeAlreadyExistsError()
        for field, value in details.items():
            setattr(event, field, value)
        return self._events.save(event)

    def _existing(self, event_id: int) -> Event:
        event = self._events.get(event_id)
        if event is None:
            raise EventNotFoundError()
        return event
