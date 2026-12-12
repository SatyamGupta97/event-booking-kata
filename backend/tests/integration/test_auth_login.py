from unittest.mock import ANY

REGISTERED_USER = {"name": "Asha Rao", "email": "asha@example.com", "password": "s3cret-pass"}


def register(client, user=REGISTERED_USER):
    response = client.post("/api/auth/register", json=user)
    assert response.status_code == 201, response.text


def test_login_with_valid_credentials_returns_bearer_token(client):
    register(client)

    response = client.post(
        "/api/auth/login",
        json={"email": REGISTERED_USER["email"], "password": REGISTERED_USER["password"]},
    )

    assert response.status_code == 200
    assert response.json() == {"access_token": ANY, "token_type": "bearer"}
    # A JWT is three base64url segments: header.payload.signature
    assert len(response.json()["access_token"].split(".")) == 3
