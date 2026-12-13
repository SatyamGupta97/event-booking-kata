"""Data access for events."""
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.errors import EventCodeAlreadyExistsError
from app.models.event import Event
from app.repositories.unique_violations import is_unique_violation


class EventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_starting_after(self, moment: datetime) -> list[Event]:
        query = select(Event).where(Event.starts_at > moment).order_by(Event.starts_at)
        return list(self._session.scalars(query))

    def get_by_code(self, code: str) -> Event | None:
        return self._session.scalar(select(Event).where(Event.code == code))

    def add(self, event: Event) -> Event:
        """Save a new event and return it with its database-assigned id."""
        self._session.add(event)
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            if is_unique_violation(error, "events", "code"):
                raise EventCodeAlreadyExistsError() from error
            raise
        return event
