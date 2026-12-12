from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.common import ORMModel


class ProductFeatureInput(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str = Field(min_length=2, max_length=500)
    sort_order: int = 0


class ProductFeatureRead(ORMModel):
    product_feature_id: int
    title: str
    description: str
    sort_order: int


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str | None = Field(default=None, max_length=140)
    tagline: str = Field(min_length=2, max_length=255)
    description: str = Field(min_length=2)
    website_url: HttpUrl | None = None
    is_published: bool = False
    sort_order: int = 0
    features: list[ProductFeatureInput] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    slug: str | None = Field(default=None, max_length=140)
    tagline: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = Field(default=None, min_length=2)
    website_url: HttpUrl | None = None
    is_published: bool | None = None
    sort_order: int | None = None
    features: list[ProductFeatureInput] | None = None


class ProductRead(ORMModel):
    product_id: int
    name: str
    slug: str
    tagline: str
    description: str
    website_url: str | None
    is_published: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime
    features: list[ProductFeatureRead]


class PublicProductRead(ORMModel):
    name: str
    slug: str
    tagline: str
    description: str
    website_url: str | None
    features: list[ProductFeatureRead]
