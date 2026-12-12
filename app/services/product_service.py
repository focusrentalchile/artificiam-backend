from __future__ import annotations

from app.core.exceptions import ConflictError, NotFoundError
from app.core.text import slugify
from app.models import Product, ProductFeature
from app.repositories.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.product import ProductCreate, ProductFeatureInput, ProductUpdate
from app.services.slug_generator import generate_unique_slug


class ProductService:
    def __init__(self, uow: SqlAlchemyUnitOfWork) -> None:
        self._uow = uow

    def list(self, only_published: bool = False) -> list[Product]:
        return self._uow.products.list_all(only_published=only_published)

    def get(self, product_id: int) -> Product:
        product = self._uow.products.get(product_id)
        if product is None:
            raise NotFoundError("Product", product_id)
        return product

    def get_published_by_slug(self, slug: str) -> Product:
        product = self._uow.products.get_by_slug(slug)
        if product is None or not product.is_published:
            raise NotFoundError("Product", slug)
        return product

    def create(self, data: ProductCreate) -> Product:
        product = Product(
            name=data.name.strip(),
            slug=generate_unique_slug(data.slug or data.name, self._uow.products.slug_exists, 140),
            tagline=data.tagline.strip(),
            description=data.description,
            website_url=str(data.website_url) if data.website_url else None,
            is_published=data.is_published,
            sort_order=data.sort_order,
            features=self._build_features(data.features),
        )
        self._uow.products.add(product)
        self._uow.commit()
        return product

    def update(self, product_id: int, data: ProductUpdate) -> Product:
        product = self.get(product_id)
        changes = data.model_dump(exclude_unset=True, exclude={"features"})
        if "slug" in changes and changes["slug"]:
            slug = slugify(changes.pop("slug"), max_length=140)
            if self._uow.products.slug_exists(slug, exclude_product_id=product_id):
                raise ConflictError(f"Product slug '{slug}' already exists")
            product.slug = slug
        if "website_url" in changes:
            url = changes.pop("website_url")
            product.website_url = str(url) if url else None
        for field, value in changes.items():
            if value is not None:
                setattr(product, field, value)
        if data.features is not None:
            product.features = self._build_features(data.features)
        self._uow.commit()
        self._uow.session.refresh(product)
        return product

    def delete(self, product_id: int) -> None:
        self._uow.products.delete(self.get(product_id))
        self._uow.commit()

    @staticmethod
    def _build_features(features: list[ProductFeatureInput]) -> list[ProductFeature]:
        return [
            ProductFeature(
                title=f.title.strip(), description=f.description.strip(), sort_order=f.sort_order
            )
            for f in features
        ]
