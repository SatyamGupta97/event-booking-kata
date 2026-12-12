"""Protected endpoints refuse requests that do not carry a valid token.

GET /api/events is the first protected route: the brief lists all event
endpoints as protected, including viewing the list.
"""


def test_protected_route_without_token_is_rejected_with_401(client):
    response = client.get("/api/events")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
