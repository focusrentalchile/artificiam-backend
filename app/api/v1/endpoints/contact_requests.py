from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status

from app.api.deps import (
    PaginationDep,
    StaffUser,
    get_contact_notifier,
    get_contact_request_service,
)
from app.domain.enums import ContactRequestStatus
from app.schemas.common import Page
from app.schemas.contact_request import (
    ContactRequestCreate,
    ContactRequestRead,
    ContactRequestReceipt,
    ContactRequestUpdate,
)
from app.services.contact_notifier import ContactNotifier, ContactRequestNotice
from app.services.contact_request_service import ContactRequestService

router = APIRouter(prefix="/contact-requests", tags=["contact-requests"])
ServiceDep = Annotated[ContactRequestService, Depends(get_contact_request_service)]


@router.post("", response_model=ContactRequestReceipt, status_code=status.HTTP_201_CREATED)
def submit_contact_request(
    payload: ContactRequestCreate,
    service: ServiceDep,
    notifier: Annotated[ContactNotifier, Depends(get_contact_notifier)],
    background_tasks: BackgroundTasks,
):
    contact_request = service.submit(payload)
    background_tasks.add_task(notifier.notify, ContactRequestNotice.from_model(contact_request))
    return contact_request


@router.get("", response_model=Page[ContactRequestRead])
def list_contact_requests(
    _: StaffUser,
    service: ServiceDep,
    pagination: PaginationDep,
    status_filter: Annotated[ContactRequestStatus | None, Query(alias="status")] = None,
    search: str | None = None,
):
    return service.list(status_filter, search, pagination.page, pagination.page_size)


@router.get("/{contact_request_id}", response_model=ContactRequestRead)
def get_contact_request(contact_request_id: int, _: StaffUser, service: ServiceDep):
    return service.get(contact_request_id)


@router.patch("/{contact_request_id}", response_model=ContactRequestRead)
def update_contact_request(
    contact_request_id: int, payload: ContactRequestUpdate, _: StaffUser, service: ServiceDep
):
    return service.update(contact_request_id, payload)


@router.delete("/{contact_request_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact_request(contact_request_id: int, _: StaffUser, service: ServiceDep) -> None:
    service.delete(contact_request_id)
