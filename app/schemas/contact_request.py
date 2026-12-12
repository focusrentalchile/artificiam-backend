from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.domain.enums import ContactRequestStatus, Locale
from app.schemas.common import ORMModel


class ContactRequestCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    company_name: str | None = Field(default=None, max_length=150)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=40)
    message: str = Field(min_length=3, max_length=5000)
    locale: Locale = Locale.ES
    privacy_consent: bool = Field(
        description="The requester authorizes personal data processing under Law 19.628"
    )

    @field_validator("full_name", "message", "company_name", "phone", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("privacy_consent")
    @classmethod
    def require_consent(cls, value: bool) -> bool:
        if not value:
            raise ValueError("Personal data processing consent is required")
        return value


class ContactRequestUpdate(BaseModel):
    status: ContactRequestStatus | None = None
    assigned_user_id: int | None = None
    internal_notes: str | None = Field(default=None, max_length=5000)


class AssignedUserRead(ORMModel):
    user_id: int
    full_name: str


class ContactRequestRead(ORMModel):
    contact_request_id: int
    full_name: str
    company_name: str | None
    email: str
    phone: str | None
    message: str
    locale: Locale
    status: ContactRequestStatus
    internal_notes: str | None
    privacy_consent_at: datetime | None
    assigned_user: AssignedUserRead | None
    created_at: datetime
    updated_at: datetime


class ContactRequestReceipt(ORMModel):
    contact_request_id: int
    status: ContactRequestStatus
    created_at: datetime
