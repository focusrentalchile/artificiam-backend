from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Integer, String, Text, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdType, TimestampMixin, table_args

if TYPE_CHECKING:
    from app.models.product_feature import ProductFeature


class Product(TimestampMixin, Base):
    __tablename__ = "products"
    __table_args__ = table_args("Software products offered by Artificiam (e.g. TuComité)")

    product_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the product",
    )
    name: Mapped[str] = mapped_column(
        String(120), nullable=False, comment="Commercial name of the product"
    )
    slug: Mapped[str] = mapped_column(
        String(140),
        unique=True,
        nullable=False,
        comment="Unique URL-friendly identifier of the product",
    )
    tagline: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="One-line value proposition shown under the product name",
    )
    description: Mapped[str] = mapped_column(
        Text, nullable=False, comment="Long description of what the product does"
    )
    website_url: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="Optional external URL where the product can be visited"
    )
    is_published: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
        comment="Whether the product is visible on the public website (1) or hidden (0)",
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0", comment="Ascending display order"
    )

    features: Mapped[list["ProductFeature"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductFeature.sort_order",
        lazy="selectin",
    )
