"""Shared pytest fixtures."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client() -> TestClient:
    """An HTTP client talking to a freshly built app (no real server needed)."""
    return TestClient(create_app())
