"""Management commands.

python -m app.cli init-db        create tables (InnoDB) and seed roles, legal documents and admin
python -m app.cli seed           seed default data only
python -m app.cli export-schema  regenerate database/schema.sql from the models
"""

import argparse
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

import app.models  # noqa: F401
from app.core.config import get_settings
from app.db.base import Base
from app.db.schema_exporter import render_mysql_schema
from app.db.seed import seed_database
from app.db.session import build_engine, build_session_factory

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "database" / "schema.sql"


def create_database_if_missing() -> None:
    url = make_url(get_settings().database_url)
    if not url.drivername.startswith("mysql"):
        return
    server_engine = create_engine(url.set(database=""))
    with server_engine.begin() as connection:
        connection.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{url.database}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
    server_engine.dispose()


def init_db() -> None:
    create_database_if_missing()
    settings = get_settings()
    engine = build_engine(settings)
    Base.metadata.create_all(engine)
    with build_session_factory(engine)() as session:
        seed_database(session, settings)
    print("Database ready.")


def seed() -> None:
    settings = get_settings()
    with build_session_factory(build_engine(settings))() as session:
        seed_database(session, settings)
    print("Seed completed.")


def export_schema() -> None:
    SCHEMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    SCHEMA_PATH.write_text(render_mysql_schema(), encoding="utf-8")
    print(f"Schema written to {SCHEMA_PATH}")


COMMANDS = {"init-db": init_db, "seed": seed, "export-schema": export_schema}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Artificiam API management")
    parser.add_argument("command", choices=COMMANDS)
    COMMANDS[parser.parse_args().command]()
