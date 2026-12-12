from __future__ import annotations

from app.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
)
from app.core.security import PasswordHasher
from app.models import Role, User
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.common import Page
from app.schemas.user import UserCreate, UserRead, UserUpdate


class UserService:
    def __init__(self, uow: SqlAlchemyUnitOfWork, hasher: PasswordHasher) -> None:
        self._uow = uow
        self._hasher = hasher

    def list_roles(self) -> list[Role]:
        return self._uow.roles.list_all()

    def list(self, search: str | None, page: int, page_size: int) -> Page[UserRead]:
        items, total = self._uow.users.search(search, page, page_size)
        return Page[UserRead](
            items=[UserRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    def get(self, user_id: int) -> User:
        user = self._uow.users.get(user_id)
        if user is None:
            raise NotFoundError("User", user_id)
        return user

    def create(self, data: UserCreate) -> User:
        email = data.email.lower()
        if self._uow.users.get_by_email(email):
            raise ConflictError(f"A user with email {email} already exists")
        user = User(
            full_name=data.full_name.strip(),
            email=email,
            password_hash=self._hasher.hash(data.password),
            role=self._get_role(data.role_code),
            is_active=True,
        )
        self._uow.users.add(user)
        self._uow.commit()
        return user

    def update(self, user_id: int, data: UserUpdate, acting_user_id: int) -> User:
        user = self.get(user_id)
        if data.email and data.email.lower() != user.email:
            if self._uow.users.get_by_email(data.email):
                raise ConflictError(f"A user with email {data.email} already exists")
            user.email = data.email.lower()
        if data.full_name is not None:
            user.full_name = data.full_name.strip()
        if data.password:
            user.password_hash = self._hasher.hash(data.password)
        if data.role_code is not None:
            user.role = self._get_role(data.role_code)
        if data.is_active is not None:
            if user_id == acting_user_id and not data.is_active:
                raise BusinessRuleError("You cannot disable your own account")
            user.is_active = data.is_active
        self._uow.commit()
        return user

    def delete(self, user_id: int, acting_user_id: int) -> None:
        if user_id == acting_user_id:
            raise PermissionDeniedError("You cannot delete your own account")
        self._uow.users.delete(self.get(user_id))
        self._uow.commit()

    def _get_role(self, code: str) -> Role:
        role = self._uow.roles.get_by_code(code)
        if role is None:
            raise NotFoundError("Role", code)
        return role
