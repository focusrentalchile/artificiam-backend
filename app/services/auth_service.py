from collections.abc import Callable
from datetime import datetime

from app.core.exceptions import AuthenticationError
from app.core.security import JwtTokenProvider, PasswordHasher, utc_now
from app.models import User
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.auth import TokenResponse


class AuthService:
    def __init__(
        self,
        uow: SqlAlchemyUnitOfWork,
        hasher: PasswordHasher,
        tokens: JwtTokenProvider,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._uow = uow
        self._hasher = hasher
        self._tokens = tokens
        self._clock = clock

    def login(self, email: str, password: str) -> TokenResponse:
        user = self._uow.users.get_by_email(email)
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise AuthenticationError("Invalid email or password")
        if not user.is_active:
            raise AuthenticationError("User account is disabled")

        user.last_login_at = self._clock().replace(tzinfo=None)
        self._uow.commit()

        token = self._tokens.create(str(user.user_id), {"role": user.role.code})
        return TokenResponse(access_token=token, expires_in=self._tokens.expires_in_seconds)

    def resolve_user(self, token: str) -> User:
        payload = self._tokens.decode(token)
        user = self._uow.users.get(int(payload["sub"]))
        if user is None or not user.is_active:
            raise AuthenticationError("User not found or disabled")
        return user
