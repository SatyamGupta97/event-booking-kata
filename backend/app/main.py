"""Application factory.

`create_app()` builds a fresh FastAPI instance. Tests call it directly so each
test can get an app wired with its own dependencies (test database, fixed clock).
"""
from fastapi import FastAPI

from app.api.routers import auth, health


def create_app() -> FastAPI:
    app = FastAPI(title="Event Ticket Booking API")
    app.include_router(health.router)
    app.include_router(auth.router)
    return app


app = create_app()
