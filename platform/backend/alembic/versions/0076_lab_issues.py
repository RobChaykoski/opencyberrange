"""Create lab issue reports (5.63.2).

Revision ID: 0076_lab_issues
Revises: 0075_cleanroom_sessions
Create Date: 2026-11-29
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0076_lab_issues"
down_revision: Union[str, None] = "0075_cleanroom_sessions"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "lab_issues" in tables:
        return

    op.create_table(
        "lab_issues",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "institution_id",
            sa.String(length=64),
            nullable=False,
            server_default="default",
        ),
        sa.Column(
            "lab_id",
            sa.Integer(),
            sa.ForeignKey("labs.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("lab_slug", sa.String(length=150), nullable=False),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "course_id",
            sa.Integer(),
            sa.ForeignKey("courses.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("step", sa.String(length=120), nullable=True),
        sa.Column("category", sa.String(length=16), nullable=False, server_default="bug"),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column(
            "is_anonymous", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="open"),
        sa.Column("resolution_note", sa.String(length=500), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("ix_lab_issues_institution_id", "lab_issues", ["institution_id"])
    op.create_index("ix_lab_issues_lab_id", "lab_issues", ["lab_id"])
    op.create_index("ix_lab_issues_lab_slug", "lab_issues", ["lab_slug"])
    op.create_index("ix_lab_issues_user_id", "lab_issues", ["user_id"])
    op.create_index("ix_lab_issues_status", "lab_issues", ["status"])
    op.create_index("ix_lab_issues_lab_status", "lab_issues", ["lab_slug", "status"])
    op.create_index(
        "ix_lab_issues_institution_created",
        "lab_issues",
        ["institution_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_table("lab_issues")
