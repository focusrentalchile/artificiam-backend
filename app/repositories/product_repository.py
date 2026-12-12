from sqlalchemy import select

from app.models import Product
from app.repositories.base import SqlAlchemyRepository


class ProductRepository(SqlAlchemyRepository[Product]):
    model = Product

    def get_by_slug(self, slug: str) -> Product | None:
        return self.session.scalar(select(Product).where(Product.slug == slug))

    def slug_exists(self, slug: str, exclude_product_id: int | None = None) -> bool:
        stmt = select(Product.product_id).where(Product.slug == slug)
        if exclude_product_id is not None:
            stmt = stmt.where(Product.product_id != exclude_product_id)
        return self.session.scalar(stmt.limit(1)) is not None

    def list_all(self, only_published: bool = False) -> list[Product]:
        stmt = select(Product).order_by(Product.sort_order, Product.product_id)
        if only_published:
            stmt = stmt.where(Product.is_published.is_(True))
        return list(self.session.scalars(stmt))
