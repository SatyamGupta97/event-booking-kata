import sqlite3
from contextlib import closing
from unittest.mock import ANY

import bcrypt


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


def test_register_stores_password_as_bcrypt_hash_not_plain_text(client, database_path):
    client.post(
        "/api/auth/register",
        json={"name": "Asha Rao", "email": "asha@example.com", "password": "s3cret-pass"},
    )

    # Read the database file directly, bypassing app code, to check what is really on disk.
    with closing(sqlite3.connect(database_path)) as db:
        row = db.execute(
            "SELECT password_hash FROM users WHERE email = ?", ("asha@example.com",)
        ).fetchone()

    assert row is not None, "user was not persisted"
    stored_hash = row[0]
    assert stored_hash != "s3cret-pass"
    assert bcrypt.checkpw(b"s3cret-pass", stored_hash.encode())
