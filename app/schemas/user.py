from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.domain.enums import RoleCode
from app.schemas.common import ORMModel


class RoleRead(ORMModel):
    role_id: int
    code: str
    name: str
    description: str | None


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role_code: RoleCode = RoleCode.EDITOR


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
    role_code: RoleCode | None = None
    is_active: bool | None = None


class ProfileUpdate(BaseModel):
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserRead(ORMModel):
    user_id: int
    full_name: str
    email: str
    is_active: bool
    last_login_at: datetime | None
    created_at: datetime
    role: RoleRead
