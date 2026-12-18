from datetime import datetime

from pydantic import BaseModel, Field, computed_field, field_validator

from app.core.html import html_to_text, sanitize_html, summarize_html
from app.schemas.common import ORMModel


def normalize_keywords(value: str) -> str:
    seen: dict[str, None] = {}
    for keyword in value.split(","):
        cleaned = " ".join(keyword.split())
        if cleaned and cleaned.lower() not in {k.lower() for k in seen}:
            seen[cleaned] = None
    return ", ".join(seen)


class PostWrite(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    body: str = Field(min_length=1)
    cover_image_url: str | None = Field(default=None, max_length=500)
    keywords: str = Field(default="", max_length=500)
    meta_title: str | None = Field(default=None, max_length=200)
    meta_description: str | None = Field(default=None, max_length=320)

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        return value.strip()

    @field_validator("body")
    @classmethod
    def sanitize_body(cls, value: str) -> str:
        cleaned = sanitize_html(value)
        if not html_to_text(cleaned):
            raise ValueError("Content cannot be empty")
        return cleaned

    @field_validator("cover_image_url", mode="before")
    @classmethod
    def clean_cover(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, str):
            cleaned = value.strip()
            return cleaned or None
        return value

    @field_validator("keywords")
    @classmethod
    def clean_keywords(cls, value: str) -> str:
        return normalize_keywords(value)

    @field_validator("meta_title", "meta_description", mode="before")
    @classmethod
    def clean_meta(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, str):
            cleaned = value.strip()
            return cleaned or None
        return value


class PostCreate(PostWrite):
    pass


class PostUpdate(PostWrite):
    pass


class PostAuthorRead(ORMModel):
    user_id: int
    full_name: str


class PostRead(ORMModel):
    post_id: int
    title: str
    slug: str
    body: str
    cover_image_url: str | None
    keywords: str
    meta_title: str | None = None
    meta_description: str | None = None
    created_at: datetime
    updated_at: datetime
    author: PostAuthorRead


class PublicPostRead(ORMModel):
    title: str
    slug: str
    body: str
    cover_image_url: str | None
    keywords: str
    meta_title: str | None = None
    meta_description: str | None = None
    created_at: datetime

    @computed_field
    @property
    def summary(self) -> str:
        return summarize_html(self.body)
