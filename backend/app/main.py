"""Application factory.

`create_app()` builds a fresh FastAPI instance. Tests call it directly so each
test can get an app wired with its own dependencies (test database, fixed clock).
"""
from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="Event Ticket Booking API")

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/auth/register", status_code=201)
    def register(payload: dict) -> dict:
        return {"id": 1, "name": payload["name"], "email": payload["email"], "role": "USER"}

    return app


app = create_app()
