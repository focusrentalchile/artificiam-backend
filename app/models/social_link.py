from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdType, TimestampMixin, enum_column, table_args
from app.domain.enums import SocialNetwork


class SocialLink(TimestampMixin, Base):
    __tablename__ = "social_links"
    __table_args__ = table_args("Social network profiles linked from the website footer")

    social_link_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the social link",
    )
    network: Mapped[SocialNetwork] = mapped_column(
        enum_column(SocialNetwork, "social_network"),
        unique=True,
        nullable=False,
        comment="Social network: facebook, instagram, linkedin, x, youtube, tiktok or whatsapp",
    )
    url: Mapped[str] = mapped_column(
        String(500), nullable=False, comment="Public URL of the profile on the social network"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0", comment="Ascending display order"
    )
