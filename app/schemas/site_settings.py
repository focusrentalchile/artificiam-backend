from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, field_validator

from app.core.html import sanitize_html
from app.domain.enums import LegalDocumentCode, SocialNetwork
from app.schemas.common import ORMModel


class LegalDocumentUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    body: str = Field(default="")

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        return value.strip()

    @field_validator("body")
    @classmethod
    def sanitize_body(cls, value: str) -> str:
        return sanitize_html(value)


class LegalDocumentRead(ORMModel):
    code: LegalDocumentCode
    title: str
    body: str
    updated_at: datetime


class SocialLinkWrite(BaseModel):
    network: SocialNetwork
    url: HttpUrl
    sort_order: int = Field(default=0, ge=0, le=999)


class SocialLinkRead(ORMModel):
    social_link_id: int
    network: SocialNetwork
    url: str
    sort_order: int


class PublicSocialLinkRead(ORMModel):
    network: SocialNetwork
    url: str
