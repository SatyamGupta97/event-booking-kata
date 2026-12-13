"""GET /api/bookings/me: the caller's own bookings, newest first."""
from unittest.mock import ANY

from sqlalchemy import update

from app.models.booking import Booking


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def register_and_log_in(client, email):
    credentials = {"email": email, "password": "member-pass-123"}
    registered = client.post("/api/auth/register", json={"name": "Other", **credentials})
    assert registered.status_code == 201, registered.text
    return client.post("/api/auth/login", json=credentials).json()["access_token"]


def book(client, token, event_id, tickets):
    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=auth(token)
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_my_bookings_lists_only_my_own_newest_first_with_event_details(
    client, user_token, create_event
):
    other_token = register_and_log_in(client, "other@example.com")
    rock = create_event(code="ROCK-01", name="Rock Night", ticketPriceCents=2500)
    jazz = create_event(
        code="JAZZ-01", name="Jazz Evening", venue="Riverside Hall", ticketPriceCents=4000
    )
    first = book(client, user_token, rock["id"], 2)
    theirs = book(client, other_token, rock["id"], 1)
    second = book(client, user_token, jazz["id"], 1)
    # Cancelled bookings stay in the history (set directly: cancel has no route yet).
    with client.app.state.session_factory() as session:
        session.execute(update(Booking).where(Booking.id == first["id"]).values(status="CANCELLED"))
        session.commit()

    mine = client.get("/api/bookings/me", headers=auth(user_token))
    others = client.get("/api/bookings/me", headers=auth(other_token))

    assert mine.status_code == 200, mine.text
    assert mine.json() == [
        {
            "id": second["id"], "eventId": jazz["id"], "tickets": 1, "totalPriceCents": 4000,
            "status": "CONFIRMED", "bookedAt": ANY,
            "event": {
                "id": jazz["id"], "code": "JAZZ-01", "name": "Jazz Evening",
                "venue": "Riverside Hall", "category": "concert", "startsAt": jazz["startsAt"],
            },
        },
        {
            "id": first["id"], "eventId": rock["id"], "tickets": 2, "totalPriceCents": 5000,
            "status": "CANCELLED", "bookedAt": ANY,
            "event": {
                "id": rock["id"], "code": "ROCK-01", "name": "Rock Night",
                "venue": "Main Hall", "category": "concert", "startsAt": rock["startsAt"],
            },
        },
    ]
    assert [booking["id"] for booking in others.json()] == [theirs["id"]]
