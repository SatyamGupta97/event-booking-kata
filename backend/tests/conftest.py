"""Shared pytest fixtures."""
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
def client(database_path: Path, jwt_secret: str, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """An HTTP client talking to a freshly built app (no real server needed),
    pointed at this test's own database file and JWT secret."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")
    monkeypatch.setenv("JWT_SECRET", jwt_secret)
    return TestClient(create_app())
