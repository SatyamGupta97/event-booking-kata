"""GET /api/events: upcoming events, soonest first."""
from datetime import UTC, datetime

from app.models.event import Event
from app.repositories.event_repository import EventRepository


def create_event(client, admin_token, code, starts_at):
    response = client.post(
        "/api/events",
        json={
            "code": code, "name": f"Event {code}", "venue": "Main Hall",
            "category": "concert", "startsAt": starts_at, "ticketPriceCents": 2500,
            "seatsAvailable": 100,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 201, response.text


def add_past_event(client, code):
    # The API refuses past start times, so this goes straight to the repository.
    with client.app.state.session_factory() as session:
        EventRepository(session).add(
            Event(
                code=code, name=f"Event {code}", venue="Main Hall", category="concert",
                starts_at=datetime(2020, 3, 1, 19, tzinfo=UTC), ticket_price_cents=2500,
                seats_available=100,
            )
        )


def test_list_shows_only_upcoming_events_soonest_first(client, admin_token, user_token):
    create_event(client, admin_token, "LATER", "2031-06-01T19:00:00Z")
    add_past_event(client, "PAST")
    create_event(client, admin_token, "SOONER", "2030-03-01T19:00:00Z")

    response = client.get("/api/events", headers={"Authorization": f"Bearer {user_token}"})

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["SOONER", "LATER"]
