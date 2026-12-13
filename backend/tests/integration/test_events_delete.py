"""DELETE /api/events/{id}: admins delete events."""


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
