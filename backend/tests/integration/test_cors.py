"""CORS: the browser app (Vercel) may call the API (Render); other sites may not."""
import pytest


def preflight(client, origin):
    return client.options(
        "/api/events",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )


@pytest.mark.parametrize(
    "origin", ["https://tickets.example.app", "http://localhost:5173"], ids=["vercel", "local"]
)
def test_configured_origins_may_call_the_api(make_client, origin):
    client = make_client(CORS_ORIGINS="https://tickets.example.app, http://localhost:5173")

    response = preflight(client, origin)

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin


def test_other_origins_are_not_allowed(make_client):
    client = make_client(CORS_ORIGINS="https://tickets.example.app")

    response = preflight(client, "https://evil.example.com")

    assert "access-control-allow-origin" not in response.headers


def test_vite_dev_server_is_allowed_by_default(client):
    response = preflight(client, "http://localhost:5173")

    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
