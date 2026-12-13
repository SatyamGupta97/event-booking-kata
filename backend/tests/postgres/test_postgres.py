"""The cases where Postgres behaves differently from the SQLite the suite runs on.

- A unique violation is reported by constraint name, not by message.
- Concurrent writers really run in parallel instead of queueing for one lock.
- Times and case-insensitive search go through Postgres's own types and ILIKE.

Opt-in: skipped unless TEST_POSTGRES_URL is set (see conftest.py).
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
import threading

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.errors import EmailAlreadyRegisteredError, EventCodeAlreadyExistsError
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository


@pytest.fixture
def session(client: TestClient):
    with client.app.state.session_factory() as session:
        yield session


def test_duplicate_email_raced_past_the_service_is_still_a_409_error(session: Session):
    users = UserRepository(session)
    users.add(User(name="Asha", email="asha@example.com", password_hash="x", role="USER"))

    # Simulates two registrations that both passed AuthService's lookup.
    with pytest.raises(EmailAlreadyRegisteredError):
        users.add(User(name="Other", email="asha@example.com", password_hash="x", role="USER"))


def test_duplicate_code_raced_past_the_service_is_still_a_409_error(session: Session):
    events = EventRepository(session)

    def event() -> Event:
        return Event(
            code="ROCK-01", name="Rock Night", venue="Main Hall", category="concert",
            starts_at=datetime(2030, 3, 1, 19, tzinfo=UTC), ticket_price_cents=2500,
            seats_available=100,
        )

    events.add(event())
    with pytest.raises(EventCodeAlreadyExistsError):
        events.add(event())


ATTEMPTS = 10
SEATS = 5


def test_concurrent_bookings_never_oversell(client, user_token, create_event, seats_left):
    created = create_event(seatsAvailable=SEATS)
    start_together = threading.Barrier(ATTEMPTS)

    def attempt(_: int) -> int:
        with TestClient(client.app) as own_client:
            start_together.wait()
            return own_client.post(
                f"/api/events/{created['id']}/book",
                json={"tickets": 1},
                headers={"Authorization": f"Bearer {user_token}"},
            ).status_code

    with ThreadPoolExecutor(max_workers=ATTEMPTS) as pool:
        status_codes = sorted(pool.map(attempt, range(ATTEMPTS)))

    assert status_codes == [201] * SEATS + [409] * (ATTEMPTS - SEATS)
    assert seats_left(created["id"]) == 0
    with client.app.state.session_factory() as session:
        assert session.scalar(select(func.count()).select_from(Booking)) == SEATS


def test_book_search_and_cancel_end_to_end(client, user_token, create_event, seats_left):
    auth = {"Authorization": f"Bearer {user_token}"}
    created = create_event(name="Rock Night", startsAt="2030-03-01T19:00:00+05:30")
    assert created["startsAt"] == "2030-03-01T13:30:00Z"

    found = client.get("/api/events/search", params={"name": "rOcK"}, headers=auth)
    assert [event["code"] for event in found.json()] == ["ROCK-01"]

    booking = client.post(f"/api/events/{created['id']}/book", json={"tickets": 3}, headers=auth)
    assert booking.status_code == 201, booking.text
    assert seats_left(created["id"]) == 97

    cancelled = client.post(f"/api/bookings/{booking.json()['id']}/cancel", headers=auth)
    assert cancelled.json()["status"] == "CANCELLED"
    assert seats_left(created["id"]) == 100
