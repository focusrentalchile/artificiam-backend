"""Add posts.cover_image_url.

Revision ID: 0002_post_cover
Revises: 0001_initial
Create Date: 2026-12-12
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002_post_cover"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "posts",
        sa.Column(
            "cover_image_url",
            sa.String(length=500),
            nullable=True,
            comment="Public URL of the post cover image",
        ),
    )


def downgrade() -> None:
    op.drop_column("posts", "cover_image_url")
