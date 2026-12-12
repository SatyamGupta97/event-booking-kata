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
def client(database_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """An HTTP client talking to a freshly built app (no real server needed),
    pointed at this test's own database file."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")
    return TestClient(create_app())
