"""Locks the agreed database conventions so no future model can silently break them."""

from pathlib import Path

import pytest

import app.models  # noqa: F401
from app.db.base import Base
from app.db.schema_exporter import render_mysql_schema

TABLES = list(Base.metadata.sorted_tables)
SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database" / "schema.sql"


def singular(table_name: str) -> str:
    if table_name.endswith("ies"):
        return table_name[:-3] + "y"
    return table_name[:-1]


@pytest.mark.parametrize("table", TABLES, ids=lambda t: t.name)
def test_table_name_is_plural_snake_case(table):
    assert table.name.endswith("s")
    assert table.name == table.name.lower()


@pytest.mark.parametrize("table", TABLES, ids=lambda t: t.name)
def test_primary_key_is_singular_name_id_and_auto_increment(table):
    primary_keys = list(table.primary_key.columns)
    assert len(primary_keys) == 1
    assert primary_keys[0].name == f"{singular(table.name)}_id"
    assert primary_keys[0].autoincrement is True


@pytest.mark.parametrize("table", TABLES, ids=lambda t: t.name)
def test_every_column_and_table_has_a_comment(table):
    assert table.comment
    missing = [column.name for column in table.columns if not (column.comment or "").strip()]
    assert missing == []


@pytest.mark.parametrize("table", TABLES, ids=lambda t: t.name)
def test_tables_use_innodb_utf8mb4(table):
    assert table.kwargs["mysql_engine"] == "InnoDB"
    assert table.kwargs["mysql_charset"] == "utf8mb4"


@pytest.mark.parametrize("table", TABLES, ids=lambda t: t.name)
def test_foreign_keys_are_indexed_and_point_to_primary_keys(table):
    indexed = {column.name for index in table.indexes for column in index.columns}
    for fk in table.foreign_keys:
        assert fk.parent.name in indexed, f"{table.name}.{fk.parent.name} needs an index"
        assert fk.column.primary_key


def test_expected_relations_exist():
    relations = {
        (fk.parent.table.name, fk.column.table.name)
        for table in TABLES
        for fk in table.foreign_keys
    }
    assert relations == {
        ("users", "roles"),
        ("contact_requests", "users"),
        ("posts", "users"),
        ("product_features", "products"),
    }


def test_schema_sql_is_in_sync_with_models():
    assert SCHEMA_FILE.read_text(encoding="utf-8") == render_mysql_schema(), (
        "database/schema.sql is outdated: run `python -m app.cli export-schema`"
    )


def test_schema_sql_declares_innodb_comments_and_auto_increment():
    sql = SCHEMA_FILE.read_text(encoding="utf-8")
    assert sql.count("ENGINE=InnoDB") == len(TABLES)
    assert sql.count("AUTO_INCREMENT") == len(TABLES)
    assert "ON UPDATE CURRENT_TIMESTAMP" in sql
