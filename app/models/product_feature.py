from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdType, TimestampMixin, table_args

if TYPE_CHECKING:
    from app.models.product import Product


class ProductFeature(TimestampMixin, Base):
    __tablename__ = "product_features"
    __table_args__ = table_args("Feature bullet points listed for each product")

    product_feature_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the product feature",
    )
    product_id: Mapped[int] = mapped_column(
        IdType,
        ForeignKey("products.product_id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Product that owns the feature (FK to products.product_id)",
    )
    title: Mapped[str] = mapped_column(
        String(150), nullable=False, comment="Short feature headline"
    )
    description: Mapped[str] = mapped_column(
        String(500), nullable=False, comment="Explanation of the benefit provided by the feature"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0", comment="Ascending display order"
    )

    product: Mapped["Product"] = relationship(back_populates="features")
