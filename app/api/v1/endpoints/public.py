from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import (
    PaginationDep,
    get_legal_document_service,
    get_post_service,
    get_product_service,
    get_social_link_service,
)
from app.domain.enums import LegalDocumentCode
from app.schemas.common import Page
from app.schemas.post import PublicPostRead
from app.schemas.product import PublicProductRead
from app.schemas.site_settings import LegalDocumentRead, PublicSocialLinkRead
from app.services.post_service import PostService
from app.services.product_service import ProductService
from app.services.site_settings_service import LegalDocumentService, SocialLinkService

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/posts", response_model=Page[PublicPostRead])
def list_posts(
    service: Annotated[PostService, Depends(get_post_service)], pagination: PaginationDep
):
    return service.list_public(pagination.page, pagination.page_size)


@router.get("/posts/{slug}", response_model=PublicPostRead)
def get_post(slug: str, service: Annotated[PostService, Depends(get_post_service)]):
    return service.get_by_slug(slug)


@router.get("/products", response_model=list[PublicProductRead])
def list_published_products(service: Annotated[ProductService, Depends(get_product_service)]):
    return service.list(only_published=True)


@router.get("/products/{slug}", response_model=PublicProductRead)
def get_published_product(
    slug: str, service: Annotated[ProductService, Depends(get_product_service)]
):
    return service.get_published_by_slug(slug)


@router.get("/legal-documents/{code}", response_model=LegalDocumentRead)
def get_legal_document(
    code: LegalDocumentCode,
    service: Annotated[LegalDocumentService, Depends(get_legal_document_service)],
):
    return service.get(code)


@router.get("/social-links", response_model=list[PublicSocialLinkRead])
def list_social_links(service: Annotated[SocialLinkService, Depends(get_social_link_service)]):
    return service.list()
