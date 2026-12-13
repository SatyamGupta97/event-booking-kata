"""POST /api/bookings/{id}/cancel: only the user who booked, only before the event starts."""
from datetime import UTC, datetime
from unittest.mock import ANY

import pytest


def cancel(client, token, booking_id):
    return client.post(
        f"/api/bookings/{booking_id}/cancel", headers={"Authorization": f"Bearer {token}"}
    )


def test_user_cancels_their_booking_and_the_seats_come_back(
    client, user_token, create_event, book, seats_left
):
    event = create_event(seatsAvailable=10)
    booking = book(user_token, event["id"], 3)

    response = cancel(client, user_token, booking["id"])

    assert response.status_code == 200, response.text
    assert response.json() == {**booking, "status": "CANCELLED", "bookedAt": ANY}
    assert seats_left(event["id"]) == 10


def my_booking_status(client, token, booking_id):
    response = client.get("/api/bookings/me", headers={"Authorization": f"Bearer {token}"})
    return next(booking["status"] for booking in response.json() if booking["id"] == booking_id)


@pytest.mark.parametrize("who", ["another-user", "admin"])
def test_cancelling_someone_elses_booking_is_rejected_with_403(
    client, user_token, admin_token, new_user_token, create_event, book, seats_left, who
):
    # Only the user who made the booking may cancel it; admins are no exception.
    event = create_event(seatsAvailable=10)
    booking = book(user_token, event["id"], 3)
    intruder = admin_token if who == "admin" else new_user_token("other@example.com")

    response = cancel(client, intruder, booking["id"])

    assert response.status_code == 403
    assert response.json() == {"detail": "You can only cancel your own bookings"}
    assert my_booking_status(client, user_token, booking["id"]) == "CONFIRMED"
    assert seats_left(event["id"]) == 7


def test_cancelling_twice_is_rejected_with_409_and_seats_come_back_once(
    client, user_token, create_event, book, seats_left
):
    event = create_event(seatsAvailable=10)
    booking = book(user_token, event["id"], 3)
    cancel(client, user_token, booking["id"])

    response = cancel(client, user_token, booking["id"])

    assert response.status_code == 409
    assert response.json() == {"detail": "Booking is already cancelled"}
    assert seats_left(event["id"]) == 10


def test_cancelling_after_the_event_has_started_is_rejected_with_409(
    client, user_token, create_event, book, seats_left, clock
):
    event = create_event(seatsAvailable=10, startsAt="2030-03-01T19:00:00Z")
    booking = book(user_token, event["id"], 3)
    clock.now = datetime(2030, 3, 1, 19, 0, tzinfo=UTC)  # The moment it starts.

    response = cancel(client, user_token, booking["id"])

    assert response.status_code == 409
    assert response.json() == {"detail": "Event has already started"}
    assert my_booking_status(client, user_token, booking["id"]) == "CONFIRMED"
    assert seats_left(event["id"]) == 7


def test_cancelling_an_unknown_booking_is_rejected_with_404(client, user_token):
    response = cancel(client, user_token, 999)

    assert response.status_code == 404
    assert response.json() == {"detail": "Booking not found"}
