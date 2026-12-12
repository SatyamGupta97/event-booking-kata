"""Application factory.

`create_app()` builds a fresh FastAPI instance. Tests call it directly so each
test can get an app wired with its own dependencies (test database, fixed clock).
"""
import os

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.routers import auth, health
from app.db import Base
from app.models import user  # noqa: F401  (registers the table on Base.metadata)


def create_app() -> FastAPI:
    app = FastAPI(title="Event Ticket Booking API")

    engine = create_engine(os.environ.get("DATABASE_URL", "sqlite:///./event_booking.db"))
    Base.metadata.create_all(engine)
    app.state.session_factory = sessionmaker(engine)

    app.include_router(health.router)
    app.include_router(auth.router)
    return app


app = create_app()
