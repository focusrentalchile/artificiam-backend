from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, get_auth_service, get_user_service
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import ProfileUpdate, UserRead, UserUpdate
from app.services.auth_service import AuthService
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest, service: Annotated[AuthService, Depends(get_auth_service)]
) -> TokenResponse:
    return service.login(payload.email, payload.password)


@router.get("/me", response_model=UserRead)
def read_current_user(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)


@router.patch("/me", response_model=UserRead)
def update_current_user(
    payload: ProfileUpdate,
    user: CurrentUser,
    service: Annotated[UserService, Depends(get_user_service)],
) -> UserRead:
    updated = service.update(
        user.user_id,
        UserUpdate(email=payload.email, password=payload.password),
        acting_user_id=user.user_id,
    )
    return UserRead.model_validate(updated)
