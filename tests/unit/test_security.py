from datetime import UTC, datetime, timedelta

import pytest

from app.core.exceptions import AuthenticationError
from app.core.security import JwtTokenProvider, PasswordHasher


class TestPasswordHasher:
    def test_hash_is_not_plain_text_and_verifies(self):
        hasher = PasswordHasher(rounds=4)
        hashed = hasher.hash("Secret123!")
        assert hashed != "Secret123!"
        assert hasher.verify("Secret123!", hashed)

    def test_wrong_password_does_not_verify(self):
        hasher = PasswordHasher(rounds=4)
        assert not hasher.verify("other", hasher.hash("Secret123!"))

    def test_malformed_hash_returns_false_instead_of_raising(self):
        assert PasswordHasher(rounds=4).verify("Secret123!", "not-a-bcrypt-hash") is False


class TestJwtTokenProvider:
    def test_round_trip_keeps_subject_and_claims(self):
        provider = JwtTokenProvider("unit-secret-key-with-enough-length-12")
        payload = provider.decode(provider.create("42", {"role": "admin"}))
        assert payload["sub"] == "42"
        assert payload["role"] == "admin"

    def test_expires_in_seconds_is_derived_from_minutes(self):
        assert JwtTokenProvider("k" * 32, expires_minutes=15).expires_in_seconds == 900

    def test_expired_token_is_rejected(self):
        past = datetime.now(UTC) - timedelta(hours=2)
        provider = JwtTokenProvider("k" * 32, expires_minutes=1, clock=lambda: past)
        with pytest.raises(AuthenticationError):
            provider.decode(provider.create("1"))

    def test_token_signed_with_other_key_is_rejected(self):
        token = JwtTokenProvider("a" * 32).create("1")
        with pytest.raises(AuthenticationError):
            JwtTokenProvider("b" * 32).decode(token)
