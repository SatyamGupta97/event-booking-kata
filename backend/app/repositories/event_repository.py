"""Data access for events."""
from sqlalchemy.orm import Session

from app.models.event import Event


class EventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, event: Event) -> Event:
        """Save a new event and return it with its database-assigned id."""
        self._session.add(event)
        self._session.commit()
        return event
