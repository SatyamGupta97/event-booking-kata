"""Application factory.

`create_app()` builds a fresh FastAPI instance. Tests call it directly so each
test can get an app wired with its own dependencies (test database, fixed clock).

There is deliberately no module-level `app = create_app()`: that would build an
app (and create a database file) as a side effect of merely importing this
module. Run the server with uvicorn's factory mode instead:

    uvicorn app.main:create_app --factory --reload
"""
import os

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.error_handlers import domain_error_handler, validation_error_handler
from app.api.routers import auth, events, health
from app.db import Base
from app.domain.errors import DomainError
from app.models import user  # noqa: F401  (registers the table on Base.metadata)


def create_app() -> FastAPI:
    app = FastAPI(title="Event Ticket Booking API")

    engine = create_engine(os.environ.get("DATABASE_URL", "sqlite:///./event_booking.db"))
    Base.metadata.create_all(engine)
    app.state.session_factory = sessionmaker(engine)
    app.state.jwt_secret = os.environ["JWT_SECRET"]
    token_lifetime_minutes = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    if token_lifetime_minutes <= 0:
        raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be greater than 0")
    app.state.token_lifetime_minutes = token_lifetime_minutes

    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(DomainError, domain_error_handler)
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(events.router)
    return app

