"""Shared pytest fixtures."""
from collections.abc import Callable
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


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
def user_token(client: TestClient) -> str:
    """Register a regular user through the API, log in, and return their access token."""
    credentials = {"email": "member@example.com", "password": "member-pass-123"}
    registered = client.post("/api/auth/register", json={"name": "Member", **credentials})
    assert registered.status_code == 201, registered.text
    logged_in = client.post("/api/auth/login", json=credentials)
    assert logged_in.status_code == 200, logged_in.text
    return logged_in.json()["access_token"]
