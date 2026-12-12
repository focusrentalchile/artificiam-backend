from collections.abc import Callable, Iterator
from typing import Annotated

from fastapi import Depends, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import Settings
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.security import JwtTokenProvider, PasswordHasher
from app.domain.enums import RoleCode
from app.models import User
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.services.auth_service import AuthService
from app.services.contact_notifier import ContactNotifier
from app.services.contact_request_service import ContactRequestService
from app.services.dashboard_service import DashboardService
from app.services.post_service import PostService
from app.services.product_service import ProductService
from app.services.site_settings_service import LegalDocumentService, SocialLinkService
from app.services.user_service import UserService

bearer_scheme = HTTPBearer(auto_error=False)


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_uow(request: Request) -> Iterator[SqlAlchemyUnitOfWork]:
    with SqlAlchemyUnitOfWork(request.app.state.session_factory) as uow:
        yield uow


SettingsDep = Annotated[Settings, Depends(get_settings)]
UowDep = Annotated[SqlAlchemyUnitOfWork, Depends(get_uow)]


def get_password_hasher(settings: SettingsDep) -> PasswordHasher:
    return PasswordHasher(rounds=settings.bcrypt_rounds)


def get_token_provider(settings: SettingsDep) -> JwtTokenProvider:
    return JwtTokenProvider(
        secret_key=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        expires_minutes=settings.access_token_expire_minutes,
    )


def get_auth_service(
    uow: UowDep,
    hasher: Annotated[PasswordHasher, Depends(get_password_hasher)],
    tokens: Annotated[JwtTokenProvider, Depends(get_token_provider)],
) -> AuthService:
    return AuthService(uow, hasher, tokens)


def get_user_service(
    uow: UowDep, hasher: Annotated[PasswordHasher, Depends(get_password_hasher)]
) -> UserService:
    return UserService(uow, hasher)


def get_contact_request_service(uow: UowDep) -> ContactRequestService:
    return ContactRequestService(uow)


def get_contact_notifier(request: Request) -> ContactNotifier:
    return request.app.state.contact_notifier


def get_post_service(uow: UowDep) -> PostService:
    return PostService(uow)


def get_legal_document_service(uow: UowDep) -> LegalDocumentService:
    return LegalDocumentService(uow)


def get_social_link_service(uow: UowDep) -> SocialLinkService:
    return SocialLinkService(uow)


def get_product_service(uow: UowDep) -> ProductService:
    return ProductService(uow)


def get_dashboard_service(uow: UowDep) -> DashboardService:
    return DashboardService(uow)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    if credentials is None:
        raise AuthenticationError("Missing bearer token")
    return auth_service.resolve_user(credentials.credentials)


def require_roles(*roles: RoleCode) -> Callable[[User], User]:
    allowed = {role.value for role in roles}

    def checker(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role.code not in allowed:
            raise PermissionDeniedError("You do not have permission to perform this action")
        return user

    return checker


CurrentUser = Annotated[User, Depends(get_current_user)]
StaffUser = Annotated[User, Depends(require_roles(RoleCode.ADMIN, RoleCode.EDITOR))]
AdminUser = Annotated[User, Depends(require_roles(RoleCode.ADMIN))]


class Pagination:
    def __init__(
        self,
        page: Annotated[int, Query(ge=1)] = 1,
        page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    ) -> None:
        self.page = page
        self.page_size = page_size


PaginationDep = Annotated[Pagination, Depends()]
