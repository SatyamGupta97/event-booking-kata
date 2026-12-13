"""POST /api/events: admins create events."""
from unittest.mock import ANY

VALID_EVENT = {
    "code": "ROCK-01",
    "name": "Rock Night",
    "venue": "Main Hall",
    "category": "concert",
    "startsAt": "2030-03-01T19:00:00Z",
    "ticketPriceCents": 2500,
    "seatsAvailable": 100,
}


def test_admin_creates_an_event(client, admin_token):
    response = client.post(
        "/api/events", json=VALID_EVENT, headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 201, response.text
    assert response.json() == {"id": ANY, **VALID_EVENT}
