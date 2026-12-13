"""POST /api/events/{id}/book: a signed-in user books tickets."""
import sqlite3
from contextlib import closing
from unittest.mock import ANY

import pytest


def book(client, token, event_id, body):
    return client.post(
        f"/api/events/{event_id}/book", json=body, headers={"Authorization": f"Bearer {token}"}
    )


def test_user_books_tickets(client, user_token, create_event, seats_left):
    event = create_event(ticketPriceCents=2500, seatsAvailable=100)

    response = book(client, user_token, event["id"], {"tickets": 2})

    assert response.status_code == 201, response.text
    assert response.json() == {
        "id": ANY,
        "eventId": event["id"],
        "tickets": 2,
        "totalPriceCents": 5000,
        "status": "CONFIRMED",
        "bookedAt": ANY,
    }
    assert seats_left(event["id"]) == 98


def test_booking_total_keeps_the_price_at_the_time_of_booking(
    client, user_token, admin_token, create_event, database_path
):
    event = create_event(ticketPriceCents=2500)
    booking = book(client, user_token, event["id"], {"tickets": 2}).json()
    editable = {key: event[key] for key in ("code", "name", "venue", "category", "startsAt")}

    repriced = client.put(
        f"/api/events/{event['id']}",
        json={**editable, "ticketPriceCents": 9900},
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert repriced.status_code == 200, repriced.text
    with closing(sqlite3.connect(database_path)) as db:
        (total,) = db.execute(
            "SELECT total_price_cents FROM bookings WHERE id = ?", (booking["id"],)
        ).fetchone()
    assert total == 5000  # 2 x 2500, not 2 x 9900.


INVALID_BODIES = {
    "zero": {"tickets": 0},
    "negative": {"tickets": -1},
    "decimal": {"tickets": 1.5},
    "string": {"tickets": "2"},
    "null": {"tickets": None},
    "missing": {},
}


@pytest.mark.parametrize("body", INVALID_BODIES.values(), ids=INVALID_BODIES.keys())
def test_booking_with_invalid_ticket_count_is_rejected_with_422(
    client, user_token, create_event, seats_left, body
):
    event = create_event(seatsAvailable=100)

    response = book(client, user_token, event["id"], body)

    assert response.status_code == 422
    assert seats_left(event["id"]) == 100


def test_booking_more_tickets_than_seats_left_is_rejected_with_409(
    client, user_token, create_event, seats_left
):
    event = create_event(seatsAvailable=3)

    response = book(client, user_token, event["id"], {"tickets": 4})

    assert response.status_code == 409
    assert response.json() == {"detail": "Not enough seats available"}
    assert seats_left(event["id"]) == 3


def test_booking_exactly_the_seats_left_succeeds(client, user_token, create_event, seats_left):
    event = create_event(seatsAvailable=3)

    response = book(client, user_token, event["id"], {"tickets": 3})

    assert response.status_code == 201, response.text
    assert seats_left(event["id"]) == 0


def test_booking_an_event_that_has_started_is_rejected_with_409(
    client, user_token, add_past_event, seats_left
):
    event_id = add_past_event("OLD")

    response = book(client, user_token, event_id, {"tickets": 2})

    assert response.status_code == 409
    assert response.json() == {"detail": "Event has already started"}
    assert seats_left(event_id) == 100


def test_booking_an_unknown_event_is_rejected_with_404(client, user_token):
    response = book(client, user_token, 999, {"tickets": 2})

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}
