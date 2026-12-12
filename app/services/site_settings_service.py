from __future__ import annotations

from app.core.exceptions import ConflictError, NotFoundError
from app.domain.enums import LegalDocumentCode
from app.models import LegalDocument, SocialLink
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.site_settings import LegalDocumentUpdate, SocialLinkWrite


class LegalDocumentService:
    def __init__(self, uow: SqlAlchemyUnitOfWork) -> None:
        self._uow = uow

    def list(self) -> list[LegalDocument]:
        return self._uow.legal_documents.list_all()

    def get(self, code: LegalDocumentCode) -> LegalDocument:
        document = self._uow.legal_documents.get_by_code(code)
        if document is None:
            raise NotFoundError("Legal document", code.value)
        return document

    def update(self, code: LegalDocumentCode, data: LegalDocumentUpdate) -> LegalDocument:
        document = self.get(code)
        document.title = data.title
        document.body = data.body
        self._uow.commit()
        self._uow.session.refresh(document)
        return document


class SocialLinkService:
    def __init__(self, uow: SqlAlchemyUnitOfWork) -> None:
        self._uow = uow

    def list(self) -> list[SocialLink]:
        return self._uow.social_links.list_all()

    def get(self, social_link_id: int) -> SocialLink:
        link = self._uow.social_links.get(social_link_id)
        if link is None:
            raise NotFoundError("Social link", social_link_id)
        return link

    def create(self, data: SocialLinkWrite) -> SocialLink:
        if self._uow.social_links.network_exists(data.network):
            raise ConflictError(f"A link for '{data.network.value}' already exists")
        link = SocialLink(network=data.network, url=str(data.url), sort_order=data.sort_order)
        self._uow.social_links.add(link)
        self._uow.commit()
        return link

    def update(self, social_link_id: int, data: SocialLinkWrite) -> SocialLink:
        link = self.get(social_link_id)
        if self._uow.social_links.network_exists(data.network, exclude_id=social_link_id):
            raise ConflictError(f"A link for '{data.network.value}' already exists")
        link.network = data.network
        link.url = str(data.url)
        link.sort_order = data.sort_order
        self._uow.commit()
        self._uow.session.refresh(link)
        return link

    def delete(self, social_link_id: int) -> None:
        self._uow.social_links.delete(self.get(social_link_id))
        self._uow.commit()
