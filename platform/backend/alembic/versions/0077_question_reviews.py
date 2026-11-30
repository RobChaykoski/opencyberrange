"""Create question review state (5.63.5).

Revision ID: 0077_question_reviews
Revises: 0076_lab_issues
Create Date: 2026-11-30
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0077_question_reviews"
down_revision: Union[str, None] = "0076_lab_issues"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "question_reviews" in tables:
        return

    op.create_table(
        "question_reviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "institution_id",
            sa.String(length=64),
            nullable=False,
            server_default="default",
        ),
        sa.Column("question_key", sa.String(length=255), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("source_ref", sa.String(length=150), nullable=False, server_default=""),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="unreviewed"),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column(
            "reviewed_by",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("reviewed_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint(
            "institution_id", "question_key", name="uq_question_reviews_key"
        ),
    )
    op.create_index("ix_question_reviews_institution_id", "question_reviews", ["institution_id"])
    op.create_index("ix_question_reviews_question_key", "question_reviews", ["question_key"])
    op.create_index("ix_question_reviews_source", "question_reviews", ["source"])
    op.create_index("ix_question_reviews_status", "question_reviews", ["status"])


def downgrade() -> None:
    op.drop_table("question_reviews")
