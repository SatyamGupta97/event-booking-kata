"""PasswordHasher details that the API tests cannot observe."""
from unittest.mock import Mock

from app.security.passwords import PasswordHasher


def test_unknown_user_check_runs_at_the_same_cost_as_real_hashes(monkeypatch):
    # If the dummy hash used a different cost, unknown emails would answer
    # faster or slower than wrong passwords, and timing would leak which exist.
    hasher = PasswordHasher(rounds=4)
    checkpw = Mock(return_value=False)
    monkeypatch.setattr("app.security.passwords.bcrypt.checkpw", checkpw)

    hasher.spend_equal_time_on_unknown_user("any-password")

    (_, dummy_hash), _ = checkpw.call_args
    assert dummy_hash[:7] == b"$2b$04$"  # $2b$<cost>$: cost must match rounds=4
