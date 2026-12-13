"""POST /api/bookings/{id}/cancel: only the user who booked, only before the event starts."""
from unittest.mock import ANY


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
