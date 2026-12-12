from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdType, TimestampMixin, enum_column, table_args
from app.domain.enums import ContactRequestStatus, Locale

if TYPE_CHECKING:
    from app.models.user import User


class ContactRequest(TimestampMixin, Base):
    __tablename__ = "contact_requests"
    __table_args__ = table_args("Diagnosis requests submitted from the public website contact form")

    contact_request_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the contact request",
    )
    assigned_user_id: Mapped[int | None] = mapped_column(
        IdType,
        ForeignKey("users.user_id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Back-office user responsible for following up (FK to users.user_id)",
    )
    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False, comment="Name of the person who submitted the request"
    )
    company_name: Mapped[str | None] = mapped_column(
        String(150), nullable=True, comment="Optional company or business name of the requester"
    )
    email: Mapped[str] = mapped_column(
        String(190),
        nullable=False,
        index=True,
        comment="Email address used to reply to the requester",
    )
    phone: Mapped[str | None] = mapped_column(
        String(40), nullable=True, comment="Optional phone or WhatsApp number of the requester"
    )
    message: Mapped[str] = mapped_column(
        Text, nullable=False, comment="Process or problem the requester wants to improve"
    )
    locale: Mapped[Locale] = mapped_column(
        enum_column(Locale, "contact_request_locale"),
        nullable=False,
        default=Locale.ES,
        server_default=Locale.ES.value,
        comment="Website language used when the request was submitted (es, en)",
    )
    status: Mapped[ContactRequestStatus] = mapped_column(
        enum_column(ContactRequestStatus, "contact_request_status"),
        nullable=False,
        default=ContactRequestStatus.NEW,
        server_default=ContactRequestStatus.NEW.value,
        index=True,
        comment="Sales pipeline stage: new, contacted, qualified, won or lost",
    )
    internal_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Private notes written by the team, never shown to the requester",
    )
    privacy_consent_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        comment=(
            "UTC moment the requester authorized personal data processing under Chilean "
            "Law 19.628; NULL only for requests received before consent was collected"
        ),
    )

    assigned_user: Mapped["User | None"] = relationship(lazy="joined")
