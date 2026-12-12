from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import AdminUser, PaginationDep, get_user_service
from app.schemas.common import Page
from app.schemas.user import RoleRead, UserCreate, UserRead, UserUpdate
from app.services.user_service import UserService

router = APIRouter(tags=["users"])
ServiceDep = Annotated[UserService, Depends(get_user_service)]


@router.get("/roles", response_model=list[RoleRead])
def list_roles(_: AdminUser, service: ServiceDep):
    return service.list_roles()


@router.get("/users", response_model=Page[UserRead])
def list_users(
    _: AdminUser, service: ServiceDep, pagination: PaginationDep, search: str | None = None
):
    return service.list(search, pagination.page, pagination.page_size)


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, _: AdminUser, service: ServiceDep):
    return service.create(payload)


@router.get("/users/{user_id}", response_model=UserRead)
def get_user(user_id: int, _: AdminUser, service: ServiceDep):
    return service.get(user_id)


@router.patch("/users/{user_id}", response_model=UserRead)
def update_user(user_id: int, payload: UserUpdate, admin: AdminUser, service: ServiceDep):
    return service.update(user_id, payload, acting_user_id=admin.user_id)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, admin: AdminUser, service: ServiceDep) -> None:
    service.delete(user_id, acting_user_id=admin.user_id)
