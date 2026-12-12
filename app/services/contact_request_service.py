from __future__ import annotations

from datetime import UTC, datetime

from app.core.exceptions import NotFoundError
from app.domain.enums import ContactRequestStatus
from app.models import ContactRequest
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.common import Page
from app.schemas.contact_request import (
    ContactRequestCreate,
    ContactRequestRead,
    ContactRequestUpdate,
)


class ContactRequestService:
    def __init__(self, uow: SqlAlchemyUnitOfWork) -> None:
        self._uow = uow

    def submit(self, data: ContactRequestCreate) -> ContactRequest:
        contact_request = ContactRequest(
            full_name=data.full_name,
            company_name=data.company_name,
            email=data.email.lower(),
            phone=data.phone,
            message=data.message,
            locale=data.locale,
            status=ContactRequestStatus.NEW,
            privacy_consent_at=datetime.now(UTC).replace(tzinfo=None),
        )
        self._uow.contact_requests.add(contact_request)
        self._uow.commit()
        return contact_request

    def list(
        self,
        status: ContactRequestStatus | None,
        search: str | None,
        page: int,
        page_size: int,
    ) -> Page[ContactRequestRead]:
        items, total = self._uow.contact_requests.search(status, search, page, page_size)
        return Page[ContactRequestRead](
            items=[ContactRequestRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    def get(self, contact_request_id: int) -> ContactRequest:
        contact_request = self._uow.contact_requests.get(contact_request_id)
        if contact_request is None:
            raise NotFoundError("Contact request", contact_request_id)
        return contact_request

    def update(self, contact_request_id: int, data: ContactRequestUpdate) -> ContactRequest:
        contact_request = self.get(contact_request_id)
        changes = data.model_dump(exclude_unset=True)
        assigned_user_id = changes.get("assigned_user_id")
        if assigned_user_id is not None and self._uow.users.get(assigned_user_id) is None:
            raise NotFoundError("User", assigned_user_id)
        for field, value in changes.items():
            setattr(contact_request, field, value)
        self._uow.commit()
        self._uow.session.refresh(contact_request)
        return contact_request

    def delete(self, contact_request_id: int) -> None:
        self._uow.contact_requests.delete(self.get(contact_request_id))
        self._uow.commit()
