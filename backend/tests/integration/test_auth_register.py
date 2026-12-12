from unittest.mock import ANY


def test_register_with_valid_details_returns_created_user(client):
    response = client.post(
        "/api/auth/register",
        json={"name": "Asha Rao", "email": "asha@example.com", "password": "s3cret-pass"},
    )

    assert response.status_code == 201
    # Exact match: also proves no password or hash leaks into the response.
    assert response.json() == {
        "id": ANY,
        "name": "Asha Rao",
        "email": "asha@example.com",
        "role": "USER",
    }
