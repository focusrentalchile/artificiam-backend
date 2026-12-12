from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import StaffUser, get_legal_document_service, get_social_link_service
from app.domain.enums import LegalDocumentCode
from app.schemas.site_settings import (
    LegalDocumentRead,
    LegalDocumentUpdate,
    SocialLinkRead,
    SocialLinkWrite,
)
from app.services.site_settings_service import LegalDocumentService, SocialLinkService

router = APIRouter(tags=["site settings"])
LegalServiceDep = Annotated[LegalDocumentService, Depends(get_legal_document_service)]
SocialServiceDep = Annotated[SocialLinkService, Depends(get_social_link_service)]


@router.get("/legal-documents", response_model=list[LegalDocumentRead])
def list_legal_documents(_: StaffUser, service: LegalServiceDep):
    return service.list()


@router.get("/legal-documents/{code}", response_model=LegalDocumentRead)
def get_legal_document(code: LegalDocumentCode, _: StaffUser, service: LegalServiceDep):
    return service.get(code)


@router.put("/legal-documents/{code}", response_model=LegalDocumentRead)
def update_legal_document(
    code: LegalDocumentCode, payload: LegalDocumentUpdate, _: StaffUser, service: LegalServiceDep
):
    return service.update(code, payload)


@router.get("/social-links", response_model=list[SocialLinkRead])
def list_social_links(_: StaffUser, service: SocialServiceDep):
    return service.list()


@router.post("/social-links", response_model=SocialLinkRead, status_code=status.HTTP_201_CREATED)
def create_social_link(payload: SocialLinkWrite, _: StaffUser, service: SocialServiceDep):
    return service.create(payload)


@router.put("/social-links/{social_link_id}", response_model=SocialLinkRead)
def update_social_link(
    social_link_id: int, payload: SocialLinkWrite, _: StaffUser, service: SocialServiceDep
):
    return service.update(social_link_id, payload)


@router.delete("/social-links/{social_link_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_social_link(social_link_id: int, _: StaffUser, service: SocialServiceDep) -> None:
    service.delete(social_link_id)
