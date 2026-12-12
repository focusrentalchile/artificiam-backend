"""Management commands.

python -m app.cli init-db         create tables (legacy) and seed
python -m app.cli migrate         alembic upgrade head (+ seed)
python -m app.cli migrate-stamp   mark DB as current without running DDL
python -m app.cli seed            seed default data only
python -m app.cli export-schema   regenerate database/schema.sql from the models
"""

import argparse
import subprocess
import sys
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
BACKEND_ROOT = Path(__file__).resolve().parent.parent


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


def _alembic(*args: str) -> None:
    cmd = [sys.executable, "-m", "alembic", *args]
    completed = subprocess.run(cmd, cwd=BACKEND_ROOT, check=False)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


def init_db() -> None:
    """Legacy bootstrap: create_all + seed. Prefer `migrate` going forward."""
    create_database_if_missing()
    settings = get_settings()
    engine = build_engine(settings)
    Base.metadata.create_all(engine)
    with build_session_factory(engine)() as session:
        seed_database(session, settings)
    _alembic("stamp", "head")
    print("Database ready (tables + seed + alembic stamped).")


def migrate() -> None:
    create_database_if_missing()
    _alembic("upgrade", "head")
    settings = get_settings()
    with build_session_factory(build_engine(settings))() as session:
        seed_database(session, settings)
    print("Migrations applied and seed ensured.")


def migrate_stamp() -> None:
    """For DBs already created with init-db: record current revision without DDL."""
    _alembic("stamp", "head")
    print("Alembic stamped at head.")


def seed() -> None:
    settings = get_settings()
    with build_session_factory(build_engine(settings))() as session:
        seed_database(session, settings)
    print("Seed completed.")


def export_schema() -> None:
    SCHEMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    SCHEMA_PATH.write_text(render_mysql_schema(), encoding="utf-8")
    print(f"Schema written to {SCHEMA_PATH}")


COMMANDS = {
    "init-db": init_db,
    "migrate": migrate,
    "migrate-stamp": migrate_stamp,
    "seed": seed,
    "export-schema": export_schema,
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Artificiam API management")
    parser.add_argument("command", choices=COMMANDS)
    COMMANDS[parser.parse_args().command]()