from sqlalchemy import or_, select

from app.domain.enums import ContactRequestStatus
from app.models import ContactRequest
from app.repositories.base import SqlAlchemyRepository


class ContactRequestRepository(SqlAlchemyRepository[ContactRequest]):
    model = ContactRequest

    def search(
        self,
        status: ContactRequestStatus | None,
        search: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[ContactRequest], int]:
        stmt = select(ContactRequest).order_by(ContactRequest.contact_request_id.desc())
        if status:
            stmt = stmt.where(ContactRequest.status == status)
        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    ContactRequest.full_name.ilike(pattern),
                    ContactRequest.email.ilike(pattern),
                    ContactRequest.company_name.ilike(pattern),
                )
            )
        return self.paginate(stmt, page, page_size)
