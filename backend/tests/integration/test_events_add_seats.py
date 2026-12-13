"""POST /api/events/{id}/add-seats: admins add seats to an event."""
import pytest


def add_seats(client, admin_token, event_id, body):
    return client.post(
        f"/api/events/{event_id}/add-seats",
        json=body,
        headers={"Authorization": f"Bearer {admin_token}"},
    )


def test_admin_adds_seats(client, admin_token, create_event, seats_left):
    event = create_event(seatsAvailable=100)

    response = add_seats(client, admin_token, event["id"], {"seats": 50})

    assert response.status_code == 200, response.text
    assert response.json() == {**event, "seatsAvailable": 150}
    assert seats_left(event["id"]) == 150


INVALID_BODIES = {
    "zero": {"seats": 0},
    "negative": {"seats": -5},
    "decimal": {"seats": 1.5},
    "string": {"seats": "50"},
    "missing": {},
}


@pytest.mark.parametrize("body", INVALID_BODIES.values(), ids=INVALID_BODIES.keys())
def test_add_seats_with_invalid_count_is_rejected_with_422(
    client, admin_token, create_event, seats_left, body
):
    event = create_event(seatsAvailable=100)

    response = add_seats(client, admin_token, event["id"], body)

    assert response.status_code == 422
    assert seats_left(event["id"]) == 100


def test_add_seats_to_an_unknown_event_is_rejected_with_404(client, admin_token):
    response = add_seats(client, admin_token, 999, {"seats": 50})

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}
