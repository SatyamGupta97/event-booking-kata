import sqlite3
from contextlib import closing
from unittest.mock import ANY

import bcrypt
import pytest

VALID_REGISTRATION = {"name": "Asha Rao", "email": "asha@example.com", "password": "s3cret-pass"}


def test_register_with_valid_details_returns_created_user(client):
    response = client.post("/api/auth/register", json=VALID_REGISTRATION)

    assert response.status_code == 201
    # Exact match: also proves no password or hash leaks into the response.
    assert response.json() == {
        "id": ANY,
        "name": "Asha Rao",
        "email": "asha@example.com",
        "role": "USER",
    }


def test_register_stores_password_as_bcrypt_hash_not_plain_text(client, database_path):
    client.post("/api/auth/register", json=VALID_REGISTRATION)

    # Read the database file directly, bypassing app code, to check what is really on disk.
    with closing(sqlite3.connect(database_path)) as db:
        row = db.execute(
            "SELECT password_hash FROM users WHERE email = ?", (VALID_REGISTRATION["email"],)
        ).fetchone()

    assert row is not None, "user was not persisted"
    stored_hash = row[0]
    plain_password = VALID_REGISTRATION["password"]
    assert stored_hash != plain_password
    assert bcrypt.checkpw(plain_password.encode(), stored_hash.encode())


def test_register_with_already_registered_email_is_rejected_with_conflict(client, database_path):
    client.post("/api/auth/register", json=VALID_REGISTRATION)

    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "name": "Someone Else"}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Email is already registered"}
    # The rejected request must not have created a second user.
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 1


def test_register_with_registered_email_in_different_case_is_rejected_with_conflict(client):
    client.post("/api/auth/register", json=VALID_REGISTRATION)

    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "email": "ASHA@Example.COM"}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Email is already registered"}


def test_register_stores_and_returns_email_in_lowercase(client, database_path):
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "email": "Asha@Example.com"}
    )

    assert response.json()["email"] == "asha@example.com"
    with closing(sqlite3.connect(database_path)) as db:
        (stored_email,) = db.execute("SELECT email FROM users").fetchone()
    assert stored_email == "asha@example.com"


def test_register_with_registered_email_padded_with_whitespace_is_rejected_with_conflict(client):
    client.post("/api/auth/register", json=VALID_REGISTRATION)

    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "email": "  asha@example.com \t"}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Email is already registered"}


@pytest.mark.parametrize("missing_field", ["name", "email", "password"])
def test_register_with_missing_field_is_rejected_with_422(client, database_path, missing_field):
    payload = {key: value for key, value in VALID_REGISTRATION.items() if key != missing_field}

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["type"] == "missing"
    assert error["loc"] == ["body", missing_field]
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 0


@pytest.mark.parametrize(
    "bad_email", ["not-an-email", "asha@", "@example.com", "asha example.com", "asha@@example.com"]
)
def test_register_with_badly_formatted_email_is_rejected_with_422(client, database_path, bad_email):
    response = client.post("/api/auth/register", json={**VALID_REGISTRATION, "email": bad_email})

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["loc"] == ["body", "email"]
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 0


@pytest.mark.parametrize("short_password", ["", "a", "1234567"])
def test_register_with_password_shorter_than_8_characters_is_rejected_with_422(
    client, database_path, short_password
):
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "password": short_password}
    )

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["loc"] == ["body", "password"]
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 0


def test_register_with_password_of_exactly_8_characters_is_accepted(client):
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "password": "12345678"}
    )

    assert response.status_code == 201


@pytest.mark.parametrize(
    "long_password",
    [
        "a" * 73,  # 73 characters, 73 bytes
        "😀" * 19,  # only 19 characters, but 76 bytes in UTF-8 (4 bytes per emoji)
    ],
    ids=["73-ascii-bytes", "19-emoji-76-bytes"],
)
def test_register_with_password_longer_than_72_bytes_is_rejected_with_422(
    client, database_path, long_password
):
    # bcrypt only accepts up to 72 bytes; anything longer must be refused cleanly, not crash.
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "password": long_password}
    )

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["loc"] == ["body", "password"]
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 0


@pytest.mark.parametrize(
    "max_length_password",
    [
        "a" * 72,  # 72 characters, 72 bytes
        "😀" * 18,  # 18 characters, exactly 72 bytes in UTF-8
    ],
    ids=["72-ascii-bytes", "18-emoji-72-bytes"],
)
def test_register_with_password_of_exactly_72_bytes_is_accepted(client, max_length_password):
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "password": max_length_password}
    )

    assert response.status_code == 201


@pytest.mark.parametrize(
    "rejected_password",
    [
        "Sh0rt-7",  # fails the min-length rule (7 characters)
        "Too-long-secret-" * 5,  # fails the 72-byte rule (80 bytes)
    ],
    ids=["too-short", "too-long"],
)
def test_register_rejection_never_echoes_the_password_back(client, rejected_password):
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "password": rejected_password}
    )

    assert response.status_code == 422
    # Passwords in response bodies leak into logs, proxies and error monitoring.
    assert rejected_password not in response.text


def test_register_with_role_field_is_rejected_with_422(client, database_path):
    # Roles are never self-assigned; admins come only from the seed script.
    response = client.post("/api/auth/register", json={**VALID_REGISTRATION, "role": "ADMIN"})

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["loc"] == ["body", "role"]
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 0


def test_register_with_any_undeclared_field_is_rejected_with_422(client, database_path):
    # The request schema is an allowlist, not a blocklist of known-dangerous fields.
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "nickname": "ash"}
    )

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["loc"] == ["body", "nickname"]
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 0


@pytest.mark.parametrize("blank_name", ["", "   ", "\t\n"], ids=["empty", "spaces", "tab-newline"])
def test_register_with_blank_name_is_rejected_with_422(client, database_path, blank_name):
    response = client.post("/api/auth/register", json={**VALID_REGISTRATION, "name": blank_name})

    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["loc"] == ["body", "name"]
    with closing(sqlite3.connect(database_path)) as db:
        (user_count,) = db.execute("SELECT COUNT(*) FROM users").fetchone()
    assert user_count == 0


def test_register_stores_and_returns_name_with_surrounding_whitespace_trimmed(
    client, database_path
):
    response = client.post(
        "/api/auth/register", json={**VALID_REGISTRATION, "name": "  Asha Rao \t"}
    )

    assert response.json()["name"] == "Asha Rao"
    with closing(sqlite3.connect(database_path)) as db:
        (stored_name,) = db.execute("SELECT name FROM users").fetchone()
    assert stored_name == "Asha Rao"
