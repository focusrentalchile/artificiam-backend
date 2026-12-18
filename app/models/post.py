from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdType, LongText, TimestampMixin, table_args

if TYPE_CHECKING:
    from app.models.user import User


class Post(TimestampMixin, Base):
    __tablename__ = "posts"
    __table_args__ = table_args("Blog articles published on the public website")

    post_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the post",
    )
    author_user_id: Mapped[int] = mapped_column(
        IdType,
        ForeignKey("users.user_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="User who wrote the post (FK to users.user_id)",
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="Headline of the post")
    slug: Mapped[str] = mapped_column(
        String(220),
        unique=True,
        nullable=False,
        comment="Unique URL-friendly identifier of the post, generated from the title",
    )
    body: Mapped[str] = mapped_column(
        LongText, nullable=False, comment="Sanitized HTML content written in the rich text editor"
    )
    cover_image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Public URL of the post cover image",
    )
    keywords: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        default="",
        server_default="",
        comment="Comma-separated SEO keywords of the post",
    )
    meta_title: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        comment="Optional SEO title override for the public post page",
    )
    meta_description: Mapped[str | None] = mapped_column(
        String(320),
        nullable=True,
        comment="Optional SEO meta description for the public post page",
    )

    author: Mapped["User"] = relationship(lazy="joined")

