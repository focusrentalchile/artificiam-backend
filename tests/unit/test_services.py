"""Service-layer rules tested in isolation: the Unit of Work is replaced by a mock."""

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
)
from app.core.security import JwtTokenProvider, PasswordHasher
from app.domain.enums import ContactRequestStatus, LegalDocumentCode, SocialNetwork
from app.schemas.contact_request import ContactRequestCreate
from app.schemas.post import PostCreate, PostUpdate
from app.schemas.site_settings import SocialLinkWrite
from app.schemas.user import UserCreate, UserUpdate
from app.services.auth_service import AuthService
from app.services.contact_request_service import ContactRequestService
from app.services.post_service import PostService
from app.services.site_settings_service import LegalDocumentService, SocialLinkService
from app.services.user_service import UserService

FIXED_NOW = datetime(2026, 1, 15, 10, 30, tzinfo=UTC)


@pytest.fixture
def uow():
    return MagicMock()


@pytest.fixture
def hasher():
    return PasswordHasher(rounds=4)


def make_user(hasher, **overrides):
    values = {
        "user_id": 7,
        "email": "ana@example.com",
        "password_hash": hasher.hash("Secret123!"),
        "is_active": True,
        "last_login_at": None,
        "role": SimpleNamespace(code="editor"),
    }
    return SimpleNamespace(**{**values, **overrides})


class TestAuthService:
    def build(self, uow, hasher):
        tokens = JwtTokenProvider("unit-secret-key-with-enough-length-12")
        return AuthService(uow, hasher, tokens, clock=lambda: FIXED_NOW), tokens

    def test_login_returns_token_with_role_and_records_last_login(self, uow, hasher):
        user = make_user(hasher)
        uow.users.get_by_email.return_value = user
        service, tokens = self.build(uow, hasher)

        result = service.login("ana@example.com", "Secret123!")

        assert tokens.decode(result.access_token)["role"] == "editor"
        assert user.last_login_at == FIXED_NOW.replace(tzinfo=None)
        uow.commit.assert_called_once()

    def test_login_with_wrong_password_fails_without_commit(self, uow, hasher):
        uow.users.get_by_email.return_value = make_user(hasher)
        service, _ = self.build(uow, hasher)
        with pytest.raises(AuthenticationError):
            service.login("ana@example.com", "wrong")
        uow.commit.assert_not_called()

    def test_login_of_disabled_user_fails(self, uow, hasher):
        uow.users.get_by_email.return_value = make_user(hasher, is_active=False)
        service, _ = self.build(uow, hasher)
        with pytest.raises(AuthenticationError, match="disabled"):
            service.login("ana@example.com", "Secret123!")

    def test_login_of_unknown_email_fails(self, uow, hasher):
        uow.users.get_by_email.return_value = None
        service, _ = self.build(uow, hasher)
        with pytest.raises(AuthenticationError):
            service.login("nobody@example.com", "Secret123!")


class TestContactRequestService:
    def test_submit_normalizes_email_and_starts_as_new(self, uow):
        service = ContactRequestService(uow)
        created = service.submit(
            ContactRequestCreate(
                full_name="Ana",
                email="ANA@Example.com",
                message="Necesito ayuda",
                privacy_consent=True,
            )
        )
        assert created.email == "ana@example.com"
        assert created.status is ContactRequestStatus.NEW
        assert created.privacy_consent_at is not None
        uow.contact_requests.add.assert_called_once_with(created)
        uow.commit.assert_called_once()

    def test_get_missing_request_raises_not_found(self, uow):
        uow.contact_requests.get.return_value = None
        with pytest.raises(NotFoundError):
            ContactRequestService(uow).get(99)


class TestPostService:
    def test_create_builds_slug_from_title_and_commits(self, uow):
        uow.posts.slug_exists.return_value = False
        payload = PostCreate(title="  Hola Mundo ", body="<p>Cuerpo</p>", keywords="ia")

        post = PostService(uow).create(payload, author_user_id=1)

        assert (post.title, post.slug, post.keywords) == ("Hola Mundo", "hola-mundo", "ia")
        uow.posts.add.assert_called_once_with(post)
        uow.commit.assert_called_once()

    def test_updating_missing_post_raises_not_found(self, uow):
        uow.posts.get.return_value = None
        with pytest.raises(NotFoundError):
            PostService(uow).update(9, PostUpdate(title="Hola", body="<p>x</p>"))


class TestSocialLinkService:
    def test_a_network_can_only_be_added_once(self, uow):
        uow.social_links.network_exists.return_value = True
        payload = SocialLinkWrite(network=SocialNetwork.X, url="https://x.com/artificiam")
        with pytest.raises(ConflictError):
            SocialLinkService(uow).create(payload)
        uow.commit.assert_not_called()

    def test_missing_legal_document_raises_not_found(self, uow):
        uow.legal_documents.get_by_code.return_value = None
        with pytest.raises(NotFoundError):
            LegalDocumentService(uow).get(LegalDocumentCode.TERMS)


class TestUserService:
    def test_create_rejects_duplicate_email(self, uow, hasher):
        uow.users.get_by_email.return_value = make_user(hasher)
        payload = UserCreate(full_name="Ana", email="ana@example.com", password="Secret123!")
        with pytest.raises(ConflictError):
            UserService(uow, hasher).create(payload)

    def test_user_cannot_delete_own_account(self, uow, hasher):
        with pytest.raises(PermissionDeniedError):
            UserService(uow, hasher).delete(user_id=3, acting_user_id=3)

    def test_user_cannot_disable_own_account(self, uow, hasher):
        uow.users.get.return_value = make_user(hasher, user_id=3)
        with pytest.raises(BusinessRuleError):
            UserService(uow, hasher).update(3, UserUpdate(is_active=False), acting_user_id=3)
