from datetime import datetime
from enum import StrEnum

from sqlalchemy import BigInteger, DateTime, Enum, Integer, MetaData, Text, func, text
from sqlalchemy.dialects import mysql
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.schema import CreateColumn

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# BIGINT UNSIGNED on MySQL; INTEGER on SQLite so AUTOINCREMENT works in tests.
IdType = (
    BigInteger()
    .with_variant(mysql.BIGINT(unsigned=True), "mysql")
    .with_variant(Integer(), "sqlite")
)

# MEDIUMTEXT (16 MB) on MySQL: rich-text HTML easily outgrows TEXT's 64 KB.
LongText = Text().with_variant(mysql.MEDIUMTEXT(), "mysql")


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def table_args(comment: str, *constraints: object) -> tuple:
    return (
        *constraints,
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": comment,
        },
    )


def enum_column(enum_class: type[StrEnum], name: str) -> Enum:
    return Enum(
        enum_class,
        name=name,
        values_callable=lambda members: [member.value for member in members],
        validate_strings=True,
    )


@compiles(CreateColumn, "mysql")
def _mysql_on_update_timestamp(element: CreateColumn, compiler, **kw) -> str:
    ddl = compiler.visit_create_column(element, **kw)
    if element.element.info.get("mysql_on_update_current_timestamp"):
        ddl += " ON UPDATE CURRENT_TIMESTAMP"
    return ddl


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        sort_order=100,
        comment="Date and time when the record was created",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.now(),
        sort_order=101,
        info={"mysql_on_update_current_timestamp": True},
        comment="Date and time when the record was last modified",
    )
