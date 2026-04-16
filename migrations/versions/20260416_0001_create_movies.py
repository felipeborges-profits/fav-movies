"""create movies table

Revision ID: 20260416_0001
Revises:
Create Date: 2026-04-16 00:00:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20260416_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "movies",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("director", sa.String(length=120), nullable=False),
        sa.Column("release_year", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("release_year >= 1888 AND release_year <= 3000", name="ck_movies_release_year_range"),
    )
    op.create_index("ix_movies_id", "movies", ["id"], unique=False)
    op.create_index(
        "uq_movies_title_director_release_year_ci",
        "movies",
        [sa.text("lower(title)"), sa.text("lower(director)"), "release_year"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_movies_title_director_release_year_ci", table_name="movies")
    op.drop_index("ix_movies_id", table_name="movies")
    op.drop_table("movies")
