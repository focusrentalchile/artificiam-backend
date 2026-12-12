"""Adds contact_requests.privacy_consent_at (Law 19.628 consent). Safe to run more than once."""

from sqlalchemy import inspect, text

from app.core.config import get_settings
from app.db.session import build_engine

COLUMN_DDL = (
    "ALTER TABLE contact_requests ADD COLUMN privacy_consent_at DATETIME NULL "
    "COMMENT 'UTC moment the requester authorized personal data processing under Chilean "
    "Law 19.628; NULL only for requests received before consent was collected' "
    "AFTER internal_notes"
)


def main() -> None:
    engine = build_engine(get_settings())
    columns = {column["name"] for column in inspect(engine).get_columns("contact_requests")}
    if "privacy_consent_at" in columns:
        print("contact_requests.privacy_consent_at already exists")
        return
    with engine.begin() as connection:
        connection.execute(text(COLUMN_DDL))
    print("Added contact_requests.privacy_consent_at")


if __name__ == "__main__":
    main()
