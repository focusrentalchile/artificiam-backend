from sqlalchemy import select

from app.domain.enums import LegalDocumentCode, SocialNetwork
from app.models import LegalDocument, SocialLink
from app.repositories.base import SqlAlchemyRepository


class LegalDocumentRepository(SqlAlchemyRepository[LegalDocument]):
    model = LegalDocument

    def get_by_code(self, code: LegalDocumentCode) -> LegalDocument | None:
        return self.session.scalar(select(LegalDocument).where(LegalDocument.code == code))

    def list_all(self) -> list[LegalDocument]:
        return list(self.session.scalars(select(LegalDocument).order_by(LegalDocument.code)))


class SocialLinkRepository(SqlAlchemyRepository[SocialLink]):
    model = SocialLink

    def list_all(self) -> list[SocialLink]:
        stmt = select(SocialLink).order_by(SocialLink.sort_order, SocialLink.social_link_id)
        return list(self.session.scalars(stmt))

    def network_exists(self, network: SocialNetwork, exclude_id: int | None = None) -> bool:
        stmt = select(SocialLink.social_link_id).where(SocialLink.network == network)
        if exclude_id is not None:
            stmt = stmt.where(SocialLink.social_link_id != exclude_id)
        return self.session.scalar(stmt.limit(1)) is not None
