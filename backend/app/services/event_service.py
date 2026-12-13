"""Event business logic. Knows nothing about HTTP or SQL."""
from datetime import UTC, datetime

from app.domain.errors import EventCodeAlreadyExistsError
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
