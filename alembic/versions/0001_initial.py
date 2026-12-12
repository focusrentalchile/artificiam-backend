"""Initial schema (all InnoDB tables).

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-12

Creates every table from SQLAlchemy models. Safe on empty databases.
If tables already exist (from init-db), run: alembic stamp head
"""

from __future__ import annotations

from typing import Sequence, Union

import app.models  # noqa: F401
from alembic import op
from app.db.base import Base

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
