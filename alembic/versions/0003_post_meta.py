"""Add posts.meta_title and posts.meta_description.

Revision ID: 0003_post_meta
Revises: 0002_post_cover
Create Date: 2026-12-14
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0003_post_meta"
down_revision: Union[str, None] = "0002_post_cover"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "posts",
        sa.Column(
            "meta_title",
            sa.String(length=200),
            nullable=True,
            comment="Optional SEO title override for the public post page",
        ),
    )
    op.add_column(
        "posts",
        sa.Column(
            "meta_description",
            sa.String(length=320),
            nullable=True,
            comment="Optional SEO meta description for the public post page",
        ),
    )


def downgrade() -> None:
    op.drop_column("posts", "meta_description")
    op.drop_column("posts", "meta_title")
