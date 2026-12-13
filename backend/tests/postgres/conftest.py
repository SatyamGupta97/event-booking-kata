"""Fixtures for the opt-in Postgres tests.

Set TEST_POSTGRES_URL to run them, e.g. the Render database's External URL.
Each test gets its own temporary schema, dropped afterwards, so the run never
touches the app's own tables, even on a database that holds real data.
"""
import os
from collections.abc import Callable, Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.db import create_db_engine
from app.main import create_app

POSTGRES_URL = os.environ.get("TEST_POSTGRES_URL")


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    if POSTGRES_URL:
        return
    skip = pytest.mark.skip(reason="set TEST_POSTGRES_URL to run the Postgres tests")
    for item in items:
        if "tests/postgres" in item.nodeid:
            item.add_marker(skip)


@pytest.fixture
def postgres_url() -> Iterator[str]:
    """TEST_POSTGRES_URL pointed at a fresh schema that is dropped after the test."""
    schema = f"kata_test_{uuid4().hex[:12]}"
    admin = create_db_engine(POSTGRES_URL)
    with admin.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    separator = "&" if "?" in POSTGRES_URL else "?"
    # libpq "options": every connection the app opens resolves tables in this schema.
    yield f"{POSTGRES_URL}{separator}options=-csearch_path%3D{schema}"
    with admin.begin() as connection:
        connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
    admin.dispose()


@pytest.fixture
def make_client(
    postgres_url: str, jwt_secret: str, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Callable[..., TestClient]]:
    """Same as the suite's make_client, but the app runs on the test's Postgres schema."""
    built: list[TestClient] = []

    def build() -> TestClient:
        monkeypatch.setenv("DATABASE_URL", postgres_url)
        monkeypatch.setenv("JWT_SECRET", jwt_secret)
        monkeypatch.delenv("ACCESS_TOKEN_EXPIRE_MINUTES", raising=False)
        monkeypatch.delenv("CORS_ORIGINS", raising=False)
        monkeypatch.setenv("BCRYPT_ROUNDS", "4")
        client = TestClient(create_app())
        built.append(client)
        return client

    yield build
    for client in built:  # Close pooled connections so the schema can be dropped.
        client.app.state.session_factory.kw["bind"].dispose()
