"""Create clean-room sessions (6.6).

Revision ID: 0075_cleanroom_sessions
Revises: 0074_tickets
Create Date: 2026-11-29
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0075_cleanroom_sessions"
down_revision: Union[str, None] = "0074_tickets"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "cleanroom_sessions" in tables:
        return

    op.create_table(
        "cleanroom_sessions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "institution_id",
            sa.String(length=64),
            nullable=False,
            server_default="default",
        ),
        sa.Column(
            "request_id",
            sa.Integer(),
            sa.ForeignKey("research_requests.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "status", sa.String(length=16), nullable=False, server_default="active"
        ),
        sa.Column(
            "opened_by_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "opened_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
        sa.Column("closed_at", sa.DateTime(), nullable=True),
        sa.Column("dataset_path", sa.String(length=500), nullable=True),
        sa.Column("record_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("fields_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("unavailable_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("excluded_learners", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("external_endpoint", sa.String(length=500), nullable=True),
        sa.Column("external_receipt", sa.String(length=500), nullable=True),
        sa.Column("external_shared_at", sa.DateTime(), nullable=True),
    )
    op.create_index(
        "ix_cleanroom_sessions_institution_id", "cleanroom_sessions", ["institution_id"]
    )
    op.create_index(
        "ix_cleanroom_sessions_request_id", "cleanroom_sessions", ["request_id"]
    )
    op.create_index("ix_cleanroom_sessions_status", "cleanroom_sessions", ["status"])


def downgrade() -> None:
    op.drop_table("cleanroom_sessions")
