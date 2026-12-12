from unittest.mock import ANY

import jwt
import pytest

REGISTERED_USER = {"name": "Asha Rao", "email": "asha@example.com", "password": "s3cret-pass"}


def register(client, user=REGISTERED_USER) -> int:
    """Register a user through the API and return their id."""
    response = client.post("/api/auth/register", json=user)
    assert response.status_code == 201, response.text
    return response.json()["id"]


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


def test_login_token_is_signed_and_identifies_the_user_and_role(client, jwt_secret):
    user_id = register(client)

    response = client.post(
        "/api/auth/login",
        json={"email": REGISTERED_USER["email"], "password": REGISTERED_USER["password"]},
    )

    # jwt.decode also verifies the signature, so a forged or unsigned token fails here.
    claims = jwt.decode(response.json()["access_token"], jwt_secret, algorithms=["HS256"])
    assert claims["sub"] == str(user_id)  # JWT spec: "sub" is a string
    assert claims["role"] == "USER"


def test_login_with_wrong_password_is_rejected_with_401(client):
    register(client)

    response = client.post(
        "/api/auth/login",
        json={"email": REGISTERED_USER["email"], "password": "wrong-password"},
    )

    assert response.status_code == 401
    # Same message as for an unknown email, so login never reveals which emails exist.
    assert response.json() == {"detail": "Invalid email or password"}


def test_login_with_unknown_email_is_rejected_with_same_401_as_wrong_password(client):
    register(client)

    response = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": REGISTERED_USER["password"]},
    )

    assert response.status_code == 401
    # Identical to the wrong-password response, so login never reveals which emails exist.
    assert response.json() == {"detail": "Invalid email or password"}


@pytest.mark.parametrize(
    "email", [REGISTERED_USER["email"], "nobody@example.com"], ids=["registered", "unknown"]
)
@pytest.mark.parametrize(
    "long_password",
    [
        "a" * 73,  # 73 characters, 73 bytes
        "😀" * 19,  # only 19 characters, but 76 bytes in UTF-8
    ],
    ids=["73-ascii-bytes", "19-emoji-76-bytes"],
)
def test_login_with_password_longer_than_72_bytes_is_rejected_with_401(
    client, email, long_password
):
    # No account can have such a password (registration refuses it), so it is
    # simply wrong credentials. It must never reach bcrypt, which would crash.
    register(client)

    response = client.post("/api/auth/login", json={"email": email, "password": long_password})

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}


@pytest.mark.parametrize(
    "max_length_password",
    [
        "a" * 72,  # 72 characters, 72 bytes
        "😀" * 18,  # 18 characters, exactly 72 bytes in UTF-8
    ],
    ids=["72-ascii-bytes", "18-emoji-72-bytes"],
)
def test_login_with_password_of_exactly_72_bytes_succeeds(client, max_length_password):
    # Registration accepts 72 bytes, so login must too, or those users are locked out.
    register(client, {**REGISTERED_USER, "password": max_length_password})

    response = client.post(
        "/api/auth/login",
        json={"email": REGISTERED_USER["email"], "password": max_length_password},
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "typed_email",
    ["ASHA@Example.COM", "  asha@example.com \t"],
    ids=["different-case", "surrounding-whitespace"],
)
def test_login_matches_email_regardless_of_case_and_surrounding_whitespace(client, typed_email):
    # Registration stores emails trimmed and lowercased, so login must normalise the same way.
    register(client)

    response = client.post(
        "/api/auth/login", json={"email": typed_email, "password": REGISTERED_USER["password"]}
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    ("extra_env", "expected_lifetime_seconds"),
    [
        ({}, 60 * 60),
        ({"ACCESS_TOKEN_EXPIRE_MINUTES": "15"}, 15 * 60),
    ],
    ids=["default-60-minutes", "configured-15-minutes"],
)
def test_login_token_expires_after_the_configured_lifetime(
    make_client, jwt_secret, extra_env, expected_lifetime_seconds
):
    client = make_client(**extra_env)
    register(client)

    response = client.post(
        "/api/auth/login",
        json={"email": REGISTERED_USER["email"], "password": REGISTERED_USER["password"]},
    )

    claims = jwt.decode(response.json()["access_token"], jwt_secret, algorithms=["HS256"])
    # exp and iat come from the same moment of issue, so their gap is exact: no clock needed.
    assert claims["exp"] - claims["iat"] == expected_lifetime_seconds


@pytest.mark.parametrize("missing_field", ["email", "password"])
def test_login_with_missing_field_is_rejected_with_422(client, missing_field):
    register(client)
    credentials = {"email": "asha@example.com", "password": "s3cret-pass"}
    del credentials[missing_field]

    response = client.post("/api/auth/login", json=credentials)

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["type"] == "missing"
    assert error["loc"] == ["body", missing_field]


def test_login_rejection_never_echoes_the_password_back(client):
    # With the email missing, the rejected "input" would be the whole body,
    # password included.
    response = client.post("/api/auth/login", json={"password": "s3cret-pass"})

    assert response.status_code == 422
    assert "s3cret-pass" not in response.text
