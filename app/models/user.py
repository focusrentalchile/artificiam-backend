from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdType, TimestampMixin, table_args

if TYPE_CHECKING:
    from app.models.role import Role


class User(TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = table_args("Back-office users that can sign in to the admin panel")

    user_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the user",
    )
    role_id: Mapped[int] = mapped_column(
        IdType,
        ForeignKey("roles.role_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Role assigned to the user (FK to roles.role_id)",
    )
    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False, comment="First and last name of the user"
    )
    email: Mapped[str] = mapped_column(
        String(190), unique=True, nullable=False, comment="Unique lowercase email used to sign in"
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Bcrypt hash of the user password (never the plain text)",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=true(),
        comment="Whether the user is allowed to sign in (1) or is disabled (0)",
    )
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True, comment="Date and time of the last successful sign in"
    )

    role: Mapped["Role"] = relationship(back_populates="users", lazy="joined")
