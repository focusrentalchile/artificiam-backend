from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings.

    `.env` holds secrets and infrastructure only (DB, JWT, SMTP, bootstrap admin).
    Application policy (CORS) lives in `app/core/cors.py`.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Artificiam API"
    environment: str = "development"
    host: str = "0.0.0.0"
    port: int = 7141
    api_prefix: str = "/api/v1"

    database_url: str = "mysql+pymysql://root:root@localhost:3306/artificiam?charset=utf8mb4"
    database_echo: bool = False

    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    bcrypt_rounds: int = 12

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_security: Literal["starttls", "ssl", "none"] = "starttls"
    smtp_timeout_seconds: float = 15
    mail_from: str = "Artificiam <no-reply@artificiam.com>"
    contact_notification_recipients: list[str] = [
        "Javier@artificiam.com",
        "Ricardo@artificiam.com",
        "Focusrentalchile@gmail.com",
    ]

    first_admin_email: str = "admin@artificiam.com"
    first_admin_password: str = "ChangeMe123!"
    first_admin_full_name: str = "Artificiam Admin"

    public_site_url: str = "https://artificiam.com"
    indexnow_key: str = "725c3c61dc074dae966be816488f2423"
    indexnow_endpoint: str = "https://api.indexnow.org/indexnow"


@lru_cache
def get_settings() -> Settings:
    return Settings()
