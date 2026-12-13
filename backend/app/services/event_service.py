"""Event business logic. Knows nothing about HTTP or SQL."""
from app.models.event import Event
from app.repositories.event_repository import EventRepository


class EventService:
    def __init__(self, events: EventRepository) -> None:
        self._events = events

    def create(self, event: Event) -> Event:
        return self._events.add(event)
