"""DELETE /api/events/{id}: admins delete events."""
import pytest
from sqlalchemy import update

from app.models.booking import Booking


def test_admin_deletes_an_event(client, admin_token, create_event):
    event = create_event()
    headers = {"Authorization": f"Bearer {admin_token}"}

    response = client.delete(f"/api/events/{event['id']}", headers=headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=headers).json() == []


def test_delete_of_an_unknown_event_is_rejected_with_404(client, admin_token):
    response = client.delete("/api/events/999", headers={"Authorization": f"Bearer {admin_token}"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


@pytest.mark.parametrize("status", ["CONFIRMED", "CANCELLED"])
def test_delete_of_an_event_with_any_booking_is_rejected_with_409(
    client, admin_token, user_token, create_event, status
):
    # Even a cancelled booking blocks deletion, so booking history stays intact.
    event = create_event()
    booked = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert booked.status_code == 201, booked.text
    with client.app.state.session_factory() as session:
        session.execute(update(Booking).values(status=status))
        session.commit()
    headers = {"Authorization": f"Bearer {admin_token}"}

    response = client.delete(f"/api/events/{event['id']}", headers=headers)

    assert response.status_code == 409
    assert response.json() == {"detail": "Event has bookings and cannot be deleted"}
    assert [listed["id"] for listed in client.get("/api/events", headers=headers).json()] == [
        event["id"]
    ]
