"""Checks the live MySQL schema against the project conventions.

Usage: python scripts/verify_mysql_schema.py
"""

import sys
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import get_settings  # noqa: E402


def main() -> int:
    url = make_url(get_settings().database_url)
    engine = create_engine(url)
    schema = url.database
    problems: list[str] = []

    with engine.connect() as connection:
        tables = connection.execute(
            text(
                "SELECT table_name, engine, table_comment FROM information_schema.tables "
                "WHERE table_schema = :schema ORDER BY table_name"
            ),
            {"schema": schema},
        ).all()
        for name, engine_name, comment in tables:
            print(f"{name:<20} {engine_name:<8} {comment}")
            if engine_name != "InnoDB":
                problems.append(f"{name} is not InnoDB")

        missing = connection.execute(
            text(
                "SELECT table_name, column_name FROM information_schema.columns "
                "WHERE table_schema = :schema AND COALESCE(column_comment, '') = ''"
            ),
            {"schema": schema},
        ).all()
        problems += [f"{table}.{column} has no comment" for table, column in missing]

        pks = connection.execute(
            text(
                "SELECT table_name, column_name, extra FROM information_schema.columns "
                "WHERE table_schema = :schema AND column_key = 'PRI'"
            ),
            {"schema": schema},
        ).all()
        for table, column, extra in pks:
            if "auto_increment" not in extra:
                problems.append(f"{table}.{column} is not AUTO_INCREMENT")

        foreign_keys = connection.execute(
            text(
                "SELECT table_name, constraint_name, referenced_table_name, delete_rule "
                "FROM information_schema.referential_constraints WHERE constraint_schema = :schema"
            ),
            {"schema": schema},
        ).all()
        print()
        for table, name, referenced, rule in foreign_keys:
            print(f"FK {name}: {table} -> {referenced} (ON DELETE {rule})")

    print()
    if problems:
        print("Problems found:\n  " + "\n  ".join(problems))
        return 1
    print(f"OK: {len(tables)} InnoDB tables, every column commented, every PK auto-increment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
