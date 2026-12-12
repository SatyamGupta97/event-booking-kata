"""The app refuses to start with configuration that would make it misbehave."""
import pytest


@pytest.mark.parametrize("bad_minutes", ["0", "-5"], ids=["zero", "negative"])
def test_app_refuses_to_start_with_non_positive_token_lifetime(make_client, bad_minutes):
    # Otherwise it would start fine, but every token it issued would already be expired.
    with pytest.raises(ValueError, match="ACCESS_TOKEN_EXPIRE_MINUTES must be greater than 0"):
        make_client(ACCESS_TOKEN_EXPIRE_MINUTES=bad_minutes)
