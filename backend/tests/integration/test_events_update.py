"""PUT /api/events/{id}: admins replace an event's editable fields."""
import pytest

# Every editable field. seatsAvailable is deliberately absent: seats change only
# through booking, cancelling and add-seats.
UPDATE = {
    "code": "ROCK-02",
    "name": "Rock Night Encore",
    "venue": "Riverside Hall",
    "category": "theatre",
    "startsAt": "2031-07-01T20:30:00Z",
    "ticketPriceCents": 3000,
}


def admin_updates(client, admin_token, event_id, payload):
    return client.put(
        f"/api/events/{event_id}", json=payload, headers={"Authorization": f"Bearer {admin_token}"}
    )


def test_admin_updates_an_event(client, admin_token, create_event):
    event = create_event(seatsAvailable=100)

    response = admin_updates(client, admin_token, event["id"], UPDATE)

    assert response.status_code == 200, response.text
    assert response.json() == {"id": event["id"], "seatsAvailable": 100, **UPDATE}


def test_update_keeping_the_events_own_code_is_not_a_conflict(client, admin_token, create_event):
    event = create_event(code="ROCK-01")

    response = admin_updates(client, admin_token, event["id"], {**UPDATE, "code": "ROCK-01"})

    assert response.status_code == 200, response.text
    assert response.json()["name"] == "Rock Night Encore"


def test_update_of_an_unknown_event_is_rejected_with_404(client, admin_token):
    response = admin_updates(client, admin_token, 999, UPDATE)

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


def test_update_to_another_events_code_is_rejected_with_409(client, admin_token, create_event):
    create_event(code="ROCK-01")
    jazz = create_event(code="JAZZ-01", name="Jazz Evening")

    response = admin_updates(client, admin_token, jazz["id"], {**UPDATE, "code": "ROCK-01"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Event code already exists"}
    assert event_by_id(client, admin_token, jazz["id"]) == jazz


INVALID_UPDATES = {
    "seats-available-not-editable": {**UPDATE, "seatsAvailable": 500},
    **{
        f"missing-{field}": {key: value for key, value in UPDATE.items() if key != field}
        for field in UPDATE
    },
    "unknown-category": {**UPDATE, "category": "opera"},
    "negative-price": {**UPDATE, "ticketPriceCents": -1},
    "decimal-price": {**UPDATE, "ticketPriceCents": 25.5},
    "starts-in-the-past": {**UPDATE, "startsAt": "2020-03-01T19:00:00Z"},
    "no-timezone": {**UPDATE, "startsAt": "2031-07-01T20:30:00"},
}


@pytest.mark.parametrize("payload", INVALID_UPDATES.values(), ids=INVALID_UPDATES.keys())
def test_update_with_invalid_data_is_rejected_with_422(client, admin_token, create_event, payload):
    event = create_event()

    response = admin_updates(client, admin_token, event["id"], payload)

    assert response.status_code == 422
    assert event_by_id(client, admin_token, event["id"]) == event


def event_by_id(client, token, event_id):
    """The event as the list endpoint shows it now."""
    response = client.get("/api/events", headers={"Authorization": f"Bearer {token}"})
    return next(event for event in response.json() if event["id"] == event_id)


def test_update_to_another_events_code_in_other_case_is_rejected_with_409(
    client, admin_token, create_event
):
    create_event(code="ROCK-01")
    jazz = create_event(code="JAZZ-01")

    response = admin_updates(client, admin_token, jazz["id"], {**UPDATE, "code": " rock-01 "})

    assert response.status_code == 409
