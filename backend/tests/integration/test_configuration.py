"""Configuration read from the environment, and the app refusing bad values."""
import sqlite3
from contextlib import closing

import pytest


@pytest.mark.parametrize("bad_minutes", ["0", "-5"], ids=["zero", "negative"])
def test_app_refuses_to_start_with_non_positive_token_lifetime(make_client, bad_minutes):
    # Otherwise it would start fine, but every token it issued would already be expired.
    with pytest.raises(ValueError, match="ACCESS_TOKEN_EXPIRE_MINUTES must be greater than 0"):
        make_client(ACCESS_TOKEN_EXPIRE_MINUTES=bad_minutes)


@pytest.mark.parametrize(
    ("extra_env", "expected_cost"),
    [
        ({"BCRYPT_ROUNDS": None}, "12"),  # unset: the secure production default
        ({"BCRYPT_ROUNDS": "4"}, "04"),
    ],
    ids=["default-12", "configured-4"],
)
def test_password_hashes_use_the_configured_bcrypt_cost(
    make_client, database_path, extra_env, expected_cost
):
    client = make_client(**extra_env)

    client.post(
        "/api/auth/register",
        json={"name": "Asha Rao", "email": "asha@example.com", "password": "s3cret-pass"},
    )

    with closing(sqlite3.connect(database_path)) as db:
        (password_hash,) = db.execute("SELECT password_hash FROM users").fetchone()
    # A bcrypt hash looks like $2b$<cost>$<salt+hash>; the cost is the third field.
    assert password_hash.split("$")[2] == expected_cost


@pytest.mark.parametrize("bad_rounds", ["3", "17"], ids=["below-4", "above-16"])
def test_app_refuses_to_start_with_bcrypt_rounds_outside_4_to_16(make_client, bad_rounds):
    # Below 4 bcrypt refuses outright. Above 16 each hash takes many seconds (cost 31
    # would take about a day), so a typo would hang the server: refuse to start instead.
    with pytest.raises(ValueError, match="BCRYPT_ROUNDS must be between 4 and 16"):
        make_client(BCRYPT_ROUNDS=bad_rounds)
