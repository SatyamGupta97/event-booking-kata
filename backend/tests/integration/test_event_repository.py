"""EventRepository against a real SQLite file, below the service layer."""
from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import Base
from app.domain.errors import EventCodeAlreadyExistsError
from app.models.event import Event
from app.repositories.event_repository import EventRepository


@pytest.fixture
def session(database_path):
    engine = create_engine(f"sqlite:///{database_path}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def make_event(code: str) -> Event:
    return Event(
        code=code, name="Rock Night", venue="Main Hall", category="concert",
        starts_at=datetime(2030, 3, 1, 19, tzinfo=UTC), ticket_price_cents=2500,
        seats_available=100,
    )


def test_add_rejects_a_duplicate_code_even_without_the_service_check(session):
    events = EventRepository(session)
    events.add(make_event("ROCK-01"))

    # Simulates two concurrent creates that both passed EventService's lookup.
    with pytest.raises(EventCodeAlreadyExistsError):
        events.add(make_event("ROCK-01"))
