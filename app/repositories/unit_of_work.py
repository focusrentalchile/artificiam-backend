from types import TracebackType

from sqlalchemy.orm import Session, sessionmaker

from app.repositories.contact_request_repository import ContactRequestRepository
from app.repositories.post_repository import PostRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.role_repository import RoleRepository
from app.repositories.site_settings_repository import (
    LegalDocumentRepository,
    SocialLinkRepository,
)
from app.repositories.user_repository import UserRepository


class SqlAlchemyUnitOfWork:
    """Groups repositories over a single session so a use case commits or rolls back atomically."""

    roles: RoleRepository
    users: UserRepository
    contact_requests: ContactRequestRepository
    posts: PostRepository
    products: ProductRepository
    legal_documents: LegalDocumentRepository
    social_links: SocialLinkRepository

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def __enter__(self) -> "SqlAlchemyUnitOfWork":
        self.session = self._session_factory()
        self.roles = RoleRepository(self.session)
        self.users = UserRepository(self.session)
        self.contact_requests = ContactRequestRepository(self.session)
        self.posts = PostRepository(self.session)
        self.products = ProductRepository(self.session)
        self.legal_documents = LegalDocumentRepository(self.session)
        self.social_links = SocialLinkRepository(self.session)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            self.rollback()
        self.session.close()

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()
