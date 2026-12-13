"""Protected endpoints refuse requests that do not carry a valid token.

GET /api/events is the first protected route: the brief lists all event
endpoints as protected, including viewing the list.
"""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

# Claims a real token would carry; only how each bad token is signed differs.
CLAIMS = {"sub": "1", "role": "USER"}


def test_protected_route_without_token_is_rejected_with_401(client):
    response = client.get("/api/events")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_401_response_tells_the_client_to_use_a_bearer_token(client):
    # HTTP requires a 401 to name the expected auth scheme (RFC 9110, WWW-Authenticate).
    response = client.get("/api/events")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "bad_token",
    [
        "not-a-jwt",
        jwt.encode(CLAIMS, "some-other-secret-that-is-also-32-bytes-long", algorithm="HS256"),
        jwt.encode(CLAIMS, None, algorithm="none"),  # unsigned: the classic "alg: none" attack
    ],
    ids=["malformed", "signed-with-wrong-secret", "unsigned-alg-none"],
)
def test_protected_route_with_invalid_token_is_rejected_with_401(client, bad_token):
    response = client.get("/api/events", headers={"Authorization": f"Bearer {bad_token}"})

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_protected_route_with_valid_token_is_allowed(client, user_token):
    # Without this, code that rejected every request would pass all the 401 tests above.
    response = client.get("/api/events", headers={"Authorization": f"Bearer {user_token}"})

    assert response.status_code == 200


def test_protected_route_with_expired_token_is_rejected_with_401(client, jwt_secret):
    # Correctly signed with the app's own secret: the only thing wrong is the time.
    now = datetime.now(timezone.utc)
    expired_token = jwt.encode(
        {**CLAIMS, "iat": now - timedelta(minutes=61), "exp": now - timedelta(minutes=1)},
        jwt_secret,
        algorithm="HS256",
    )

    response = client.get("/api/events", headers={"Authorization": f"Bearer {expired_token}"})

    assert response.status_code == 401
    # Same message as any other bad token, so clients learn nothing about why.
    assert response.json() == {"detail": "Invalid or expired token"}
    assert response.headers["WWW-Authenticate"] == "Bearer"


ADMIN_ONLY_ROUTES = [
    ("POST", "/api/events"),
    ("PUT", "/api/events/1"),
    ("DELETE", "/api/events/1"),
    ("POST", "/api/events/1/add-seats"),
]


@pytest.mark.parametrize(
    ("method", "path"), ADMIN_ONLY_ROUTES, ids=[f"{m} {p}" for m, p in ADMIN_ONLY_ROUTES]
)
def test_admin_only_route_rejects_a_regular_user_with_403(client, user_token, method, path):
    # No request body and no such event on purpose: a non-admin is refused
    # before their input is even read or the event is looked up.
    response = client.request(method, path, headers={"Authorization": f"Bearer {user_token}"})

    assert response.status_code == 403
    assert response.json() == {"detail": "Admin access required"}


# Cancel joins this list in the cycle that creates its route.
BOOKING_ROUTES = [("POST", "/api/events/1/book"), ("GET", "/api/bookings/me")]


@pytest.mark.parametrize(
    ("method", "path"), BOOKING_ROUTES, ids=[f"{m} {p}" for m, p in BOOKING_ROUTES]
)
def test_booking_route_without_token_is_rejected_with_401(client, method, path):
    response = client.request(method, path, json={"tickets": 1})

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
