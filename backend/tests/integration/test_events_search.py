"""GET /api/events/search: filters from the brief, upcoming events only."""
import pytest

SEARCHES = {
    "name-partial-any-case": ({"name": "rOcK"}, ["ROCK"]),
    "venue-partial-any-case": ({"venue": "HALL"}, ["ROCK", "JAZZ"]),
    "category": ({"category": "conference"}, ["TECH"]),
    "date-range-inclusive": (
        {"from": "2030-04-01T19:00:00Z", "to": "2030-05-01T09:00:00Z"}, ["JAZZ", "TECH"]
    ),
    "price-range-inclusive": ({"minPriceCents": 2500, "maxPriceCents": 4000}, ["ROCK", "JAZZ"]),
    "filters-combine": ({"venue": "hall", "minPriceCents": 3000}, ["JAZZ"]),
    "past-events-excluded": ({"name": "rock classics"}, []),
}


@pytest.mark.parametrize(("params", "expected_codes"), SEARCHES.values(), ids=SEARCHES.keys())
def test_search_events(client, user_token, create_event, add_past_event, params, expected_codes):
    create_event(
        code="ROCK", name="Rock Night", venue="Main Hall", category="concert",
        startsAt="2030-03-01T19:00:00Z", ticketPriceCents=2500,
    )
    create_event(
        code="JAZZ", name="Jazz Evening", venue="Riverside Hall", category="concert",
        startsAt="2030-04-01T19:00:00Z", ticketPriceCents=4000,
    )
    create_event(
        code="TECH", name="Tech Summit", venue="Expo Centre", category="conference",
        startsAt="2030-05-01T09:00:00Z", ticketPriceCents=10000,
    )
    add_past_event("OLD", name="Rock Classics")

    response = client.get(
        "/api/events/search", params=params, headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 200, response.text
    assert [event["code"] for event in response.json()] == expected_codes


INVALID_SEARCHES = {
    "from-after-to": {"from": "2030-05-01T00:00:00Z", "to": "2030-04-01T00:00:00Z"},
    "min-above-max": {"minPriceCents": 5000, "maxPriceCents": 1000},
    "malformed-date": {"from": "next tuesday"},
}


@pytest.mark.parametrize("params", INVALID_SEARCHES.values(), ids=INVALID_SEARCHES.keys())
def test_search_with_an_invalid_range_or_date_is_rejected_with_422(client, user_token, params):
    response = client.get(
        "/api/events/search", params=params, headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 422


def test_search_with_no_filters_returns_the_same_as_the_list(
    client, user_token, create_event, add_past_event
):
    create_event(code="LATER", startsAt="2031-06-01T19:00:00Z")
    create_event(code="SOONER", startsAt="2030-03-01T19:00:00Z")
    add_past_event("PAST")
    headers = {"Authorization": f"Bearer {user_token}"}

    searched = client.get("/api/events/search", headers=headers)

    assert searched.status_code == 200
    assert searched.json() == client.get("/api/events", headers=headers).json()
