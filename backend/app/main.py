"""Application factory.

`create_app()` builds a fresh FastAPI instance. Tests call it directly so each
test can get an app wired with its own dependencies (test database, fixed clock).

There is deliberately no module-level `app = create_app()`: that would build an
app (and create a database file) as a side effect of merely importing this
module. Run the server with uvicorn's factory mode instead:

    uvicorn app.main:create_app --factory --reload
"""
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import sessionmaker

from app.api.error_handlers import domain_error_handler, validation_error_handler
from app.api.routers import auth, bookings, events, health
from app.config import load_settings
from app.db import Base, create_db_engine
from app.domain.clock import system_clock
from app.domain.errors import DomainError
from app.models import booking, event, user  # noqa: F401  (registers the tables on Base.metadata)
from app.security.passwords import PasswordHasher


def create_app() -> FastAPI:
    settings = load_settings()  # First: invalid configuration fails before any side effects.

    app = FastAPI(title="Event Ticket Booking API")
    app.state.settings = settings

    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)
    app.state.session_factory = sessionmaker(engine)
    app.state.password_hasher = PasswordHasher(settings.bcrypt_rounds)
    app.state.clock = system_clock  # Tests swap in a clock they control.

    # The frontend is served from another origin (Vercel), so the browser needs
    # CORS headers. Tokens travel in the Authorization header, not cookies.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(DomainError, domain_error_handler)
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
    return app

