"""GET /api/events: upcoming events, soonest first."""


def test_list_shows_only_upcoming_events_soonest_first(
    client, user_token, create_event, add_past_event
):
    create_event(code="LATER", startsAt="2031-06-01T19:00:00Z")
    add_past_event("PAST")
    create_event(code="SOONER", startsAt="2030-03-01T19:00:00Z")

    response = client.get("/api/events", headers={"Authorization": f"Bearer {user_token}"})

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["SOONER", "LATER"]
