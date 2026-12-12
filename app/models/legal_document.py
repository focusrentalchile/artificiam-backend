from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdType, LongText, TimestampMixin, enum_column, table_args
from app.domain.enums import LegalDocumentCode


class LegalDocument(TimestampMixin, Base):
    __tablename__ = "legal_documents"
    __table_args__ = table_args("Legal texts shown on the public website (terms, privacy)")

    legal_document_id: Mapped[int] = mapped_column(
        IdType,
        primary_key=True,
        autoincrement=True,
        comment="Auto-increment primary key of the legal document",
    )
    code: Mapped[LegalDocumentCode] = mapped_column(
        enum_column(LegalDocumentCode, "legal_document_code"),
        unique=True,
        nullable=False,
        comment="Which document this is: terms (terms of use) or privacy (privacy policy)",
    )
    title: Mapped[str] = mapped_column(
        String(150), nullable=False, comment="Heading shown above the document"
    )
    body: Mapped[str] = mapped_column(
        LongText,
        nullable=False,
        default="",
        comment="Sanitized HTML content written in the rich text editor",
    )
