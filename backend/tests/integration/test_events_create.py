"""POST /api/events: admins create events."""
import sqlite3
from contextlib import closing
from unittest.mock import ANY

import pytest

VALID_EVENT = {
    "code": "ROCK-01",
    "name": "Rock Night",
    "venue": "Main Hall",
    "category": "concert",
    "startsAt": "2030-03-01T19:00:00Z",
    "ticketPriceCents": 2500,
    "seatsAvailable": 100,
}


def admin_creates(client, admin_token, payload):
    return client.post(
        "/api/events", json=payload, headers={"Authorization": f"Bearer {admin_token}"}
    )


def test_admin_creates_an_event(client, admin_token):
    response = admin_creates(client, admin_token, VALID_EVENT)

    assert response.status_code == 201, response.text
    assert response.json() == {"id": ANY, **VALID_EVENT}


def without(field):
    return {key: value for key, value in VALID_EVENT.items() if key != field}


INVALID_EVENTS = {
    **{f"missing-{field}": without(field) for field in VALID_EVENT},
    "unknown-category": {**VALID_EVENT, "category": "opera"},
    "negative-price": {**VALID_EVENT, "ticketPriceCents": -1},
    "decimal-price": {**VALID_EVENT, "ticketPriceCents": 25.5},
    "negative-seats": {**VALID_EVENT, "seatsAvailable": -1},
    "decimal-seats": {**VALID_EVENT, "seatsAvailable": 1.5},
    "starts-in-the-past": {**VALID_EVENT, "startsAt": "2020-03-01T19:00:00Z"},
    "no-timezone": {**VALID_EVENT, "startsAt": "2030-03-01T19:00:00"},
}


@pytest.mark.parametrize("payload", INVALID_EVENTS.values(), ids=INVALID_EVENTS.keys())
def test_create_event_with_invalid_data_is_rejected_with_422(
    client, admin_token, database_path, payload
):
    response = admin_creates(client, admin_token, payload)

    assert response.status_code == 422
    with closing(sqlite3.connect(database_path)) as db:
        (event_count,) = db.execute("SELECT COUNT(*) FROM events").fetchone()
    assert event_count == 0


def test_free_event_with_no_seats_yet_is_accepted(client, admin_token):
    # Price 0 is a free event; seats 0 is fine because admins can add seats later.
    payload = {**VALID_EVENT, "ticketPriceCents": 0, "seatsAvailable": 0}

    response = admin_creates(client, admin_token, payload)

    assert response.status_code == 201, response.text


def test_create_event_with_duplicate_code_is_rejected_with_409(
    client, admin_token, database_path
):
    admin_creates(client, admin_token, VALID_EVENT)

    response = admin_creates(client, admin_token, {**VALID_EVENT, "name": "Another Night"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Event code already exists"}
    with closing(sqlite3.connect(database_path)) as db:
        rows = db.execute("SELECT code, name FROM events").fetchall()
    assert rows == [("ROCK-01", "Rock Night")]


def test_event_code_is_stored_trimmed_and_uppercased(client, admin_token):
    response = admin_creates(client, admin_token, {**VALID_EVENT, "code": "  rock-01 "})

    assert response.status_code == 201, response.text
    assert response.json()["code"] == "ROCK-01"


@pytest.mark.parametrize("same_code", ["rock-01", " ROCK-01 ", "Rock-01"])
def test_create_with_a_code_differing_only_in_case_or_whitespace_is_rejected_with_409(
    client, admin_token, same_code
):
    admin_creates(client, admin_token, VALID_EVENT)

    response = admin_creates(client, admin_token, {**VALID_EVENT, "code": same_code})

    assert response.status_code == 409
