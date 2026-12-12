"""load_settings() on its own: reading and validating, without building an app."""
import pytest

from app.config import load_settings


@pytest.fixture
def base_env(monkeypatch):
    """The minimum environment load_settings needs, isolated from the developer's shell."""
    monkeypatch.setenv("JWT_SECRET", "test-only-jwt-secret-at-least-32-bytes-long")
    for name in ("DATABASE_URL", "ACCESS_TOKEN_EXPIRE_MINUTES", "BCRYPT_ROUNDS"):
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


@pytest.mark.parametrize("rounds", ["4", "16"], ids=["min-4", "max-16"])
def test_bcrypt_rounds_at_the_boundaries_are_accepted(base_env, rounds):
    # Checked here rather than through a full app: an app would hash at this cost on
    # startup, which at 16 takes seconds. load_settings only reads and validates.
    base_env.setenv("BCRYPT_ROUNDS", rounds)

    assert load_settings().bcrypt_rounds == int(rounds)
