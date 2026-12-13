"""Render gives postgres:// or postgresql:// URLs; SQLAlchemy would pick psycopg2 for both."""
import pytest

from app.db import create_db_engine


@pytest.mark.parametrize(
    ("given", "used"),
    [
        ("postgres://u:p@db.example:5432/tickets", "postgresql+psycopg://u:p@db.example:5432/tickets"),
        ("postgresql://u:p@db.example/tickets", "postgresql+psycopg://u:p@db.example/tickets"),
        (
            "postgresql://u:p@db.example/tickets?sslmode=require",
            "postgresql+psycopg://u:p@db.example/tickets?sslmode=require",
        ),
        ("postgresql+psycopg://u:p@db.example/tickets", "postgresql+psycopg://u:p@db.example/tickets"),
        ("sqlite:///./event_booking.db", "sqlite:///./event_booking.db"),
    ],
    ids=["postgres", "postgresql", "query-kept", "already-psycopg", "sqlite-untouched"],
)
def test_engine_uses_the_psycopg_3_driver_for_postgres_urls(given, used):
    engine = create_db_engine(given)  # Builds the engine only; nothing connects.

    assert engine.url.render_as_string(hide_password=False) == used
