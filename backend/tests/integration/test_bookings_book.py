"""POST /api/events/{id}/book: a signed-in user books tickets."""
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
