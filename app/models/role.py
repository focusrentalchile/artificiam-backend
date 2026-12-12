from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdType, TimestampMixin, table_args

if TYPE_CHECKING:
    from app.models.user import User


class Role(TimestampMixin, Base):
    __tablename__ = "roles"
    __table_args__ = table_args("Access roles that define what back-office users can do")

    role_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the role",
    )
    code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        comment="Unique machine-readable role code (admin, editor)",
    )
    name: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="Human-readable role name displayed in the admin panel"
    )
    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Optional explanation of the permissions granted by the role",
    )

    users: Mapped[list["User"]] = relationship(back_populates="role")
