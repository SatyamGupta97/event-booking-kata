"""Shared pytest fixtures."""
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    """A fresh SQLite file per test, so tests never share state."""
    return tmp_path / "test.db"


@pytest.fixture
def jwt_secret() -> str:
    """The signing secret the test app uses, so tests can verify issued tokens."""
    return "test-only-jwt-secret-at-least-32-bytes-long"


@pytest.fixture
def make_client(
    database_path: Path, jwt_secret: str, monkeypatch: pytest.MonkeyPatch
) -> Callable[..., TestClient]:
    """Build an app with this test's database and secret, plus any extra env vars.

    The app reads its configuration when built, so env vars must be set first.
    Pass a variable as None to build the app with it unset.
    """

    def build(**extra_env: str | None) -> TestClient:
        monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")
        monkeypatch.setenv("JWT_SECRET", jwt_secret)
        # Never inherit a value from the developer's shell: tests see the default.
        monkeypatch.delenv("ACCESS_TOKEN_EXPIRE_MINUTES", raising=False)
        monkeypatch.delenv("CORS_ORIGINS", raising=False)
        # Cheapest bcrypt cost, for speed. Production keeps the secure default.
        monkeypatch.setenv("BCRYPT_ROUNDS", "4")
        for name, value in extra_env.items():
            if value is None:
                monkeypatch.delenv(name, raising=False)
            else:
                monkeypatch.setenv(name, value)
        return TestClient(create_app())

    return build


@pytest.fixture
def client(make_client: Callable[..., TestClient]) -> TestClient:
    """An HTTP client talking to a freshly built app with default configuration."""
    return make_client()


@pytest.fixture
def new_user_token(client: TestClient) -> Callable[[str], str]:
    """Register a regular user with this email through the API; return their token."""

    def register_and_log_in(email: str) -> str:
        credentials = {"email": email, "password": "member-pass-123"}
        registered = client.post("/api/auth/register", json={"name": "Member", **credentials})
        assert registered.status_code == 201, registered.text
        logged_in = client.post("/api/auth/login", json=credentials)
        assert logged_in.status_code == 200, logged_in.text
        return logged_in.json()["access_token"]

    return register_and_log_in


@pytest.fixture
def user_token(new_user_token: Callable[[str], str]) -> str:
    """A regular user's access token."""
    return new_user_token("member@example.com")


@pytest.fixture
def admin_token(client: TestClient) -> str:
    """Create the admin the way the seed script does, log in, and return the token.

    There is no API route that makes an admin, so this goes through
    ensure_admin on the test app's own database and hasher. Login still goes
    through the API, so the token is a real one.
    """
    credentials = {"email": "admin@example.com", "password": "admin-pass-123"}
    with client.app.state.session_factory() as session:
        AuthService(UserRepository(session), client.app.state.password_hasher).ensure_admin(
            "Site Admin", **credentials
        )
    logged_in = client.post("/api/auth/login", json=credentials)
    assert logged_in.status_code == 200, logged_in.text
    return logged_in.json()["access_token"]


@pytest.fixture
def create_event(client: TestClient, admin_token: str) -> Callable[..., dict]:
    """Create an upcoming event through the API as the admin; returns the JSON body.

    Defaults give a valid event; pass camelCase overrides, e.g. code="JAZZ-01".
    """

    def create(**overrides: object) -> dict:
        payload = {
            "code": "ROCK-01", "name": "Rock Night", "venue": "Main Hall",
            "category": "concert", "startsAt": "2030-03-01T19:00:00Z",
            "ticketPriceCents": 2500, "seatsAvailable": 100, **overrides,
        }
        response = client.post(
            "/api/events", json=payload, headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 201, response.text
        return response.json()

    return create


@pytest.fixture
def add_past_event(client: TestClient) -> Callable[..., int]:
    """Insert an event that has already started, straight through the repository.

    The API refuses past start times, so this is the only way to get one.
    """

    def add(code: str, name: str = "Old Event") -> int:
        with client.app.state.session_factory() as session:
            return EventRepository(session).add(
                Event(
                    code=code, name=name, venue="Main Hall", category="concert",
                    starts_at=datetime(2020, 3, 1, 19, tzinfo=UTC), ticket_price_cents=2500,
                    seats_available=100,
                )
            ).id

    return add


@pytest.fixture
def seats_left(client: TestClient) -> Callable[[int], int]:
    """An event's seats_available, read from the database (works for past events too)."""

    def read(event_id: int) -> int:
        with client.app.state.session_factory() as session:
            return session.get(Event, event_id).seats_available

    return read


@pytest.fixture
def book(client: TestClient) -> Callable[[str, int, int], dict]:
    """Book tickets through the API as the token's user; returns the booking JSON."""

    def make_booking(token: str, event_id: int, tickets: int) -> dict:
        response = client.post(
            f"/api/events/{event_id}/book",
            json={"tickets": tickets},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 201, response.text
        return response.json()

    return make_booking


class FakeClock:
    """Stands in for the app's clock; tests move time by setting .now."""

    def __init__(self, now: datetime) -> None:
        self.now = now

    def __call__(self) -> datetime:
        return self.now


@pytest.fixture
def clock(client: TestClient) -> FakeClock:
    """Swap the app's clock for one the test controls, starting at the real time."""
    fake = FakeClock(datetime.now(UTC))
    client.app.state.clock = fake
    return fake
