from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateIndex, CreateTable

import app.models  # noqa: F401  (registers every table in Base.metadata)
from app.db.base import Base

HEADER = """-- Artificiam database schema (MySQL 8, InnoDB, utf8mb4)
-- Generated from the SQLAlchemy models: python -m app.cli export-schema
-- Do not edit by hand; change the models and regenerate.
-- WARNING: running this script drops and recreates every table.

CREATE DATABASE IF NOT EXISTS artificiam
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE artificiam;

SET FOREIGN_KEY_CHECKS = 0;
"""


def render_mysql_schema() -> str:
    dialect = mysql.dialect()
    tables = Base.metadata.sorted_tables
    statements = [f"DROP TABLE IF EXISTS `{table.name}`;" for table in reversed(tables)]
    statements.append("")
    for table in tables:
        statements.append(f"{str(CreateTable(table).compile(dialect=dialect)).strip()};")
        for index in sorted(table.indexes, key=lambda item: item.name):
            statements.append(f"{str(CreateIndex(index).compile(dialect=dialect)).strip()};")
        statements.append("")
    return HEADER + "\n".join(statements) + "\nSET FOREIGN_KEY_CHECKS = 1;\n"
