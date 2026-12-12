from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
import jwt

from app.core.exceptions import AuthenticationError


def utc_now() -> datetime:
    return datetime.now(UTC)


class PasswordHasher:
    def __init__(self, rounds: int = 12) -> None:
        self._rounds = rounds

    def hash(self, raw_password: str) -> str:
        return bcrypt.hashpw(raw_password.encode(), bcrypt.gensalt(self._rounds)).decode()

    def verify(self, raw_password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(raw_password.encode(), password_hash.encode())
        except ValueError:
            return False


class JwtTokenProvider:
    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        expires_minutes: int = 60,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._expires_minutes = expires_minutes
        self._clock = clock

    @property
    def expires_in_seconds(self) -> int:
        return self._expires_minutes * 60

    def create(self, subject: str, claims: dict[str, Any] | None = None) -> str:
        issued_at = self._clock()
        payload = {
            **(claims or {}),
            "sub": subject,
            "iat": issued_at,
            "exp": issued_at + timedelta(minutes=self._expires_minutes),
        }
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

    def decode(self, token: str) -> dict[str, Any]:
        try:
            return jwt.decode(token, self._secret_key, algorithms=[self._algorithm])
        except jwt.PyJWTError as error:
            raise AuthenticationError("Invalid or expired token") from error
