"""Create journey tickets (5.63.9).

Revision ID: 0078_journey_tickets
Revises: 0077_question_reviews
Create Date: 2026-11-30
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0078_journey_tickets"
down_revision: Union[str, None] = "0077_question_reviews"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "journey_tickets" in tables:
        return

    op.create_table(
        "journey_tickets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "institution_id",
            sa.String(length=64),
            nullable=False,
            server_default="default",
        ),
        sa.Column("ticket_key", sa.String(length=32), nullable=True),
        sa.Column("ticket_type", sa.String(length=24), nullable=False, server_default="support"),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("priority", sa.String(length=16), nullable=False, server_default="high"),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="open"),
        sa.Column("journey_stage", sa.String(length=64), nullable=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "lab_id",
            sa.Integer(),
            sa.ForeignKey("labs.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("lab_slug", sa.String(length=150), nullable=False),
        sa.Column("session_id", sa.Integer(), nullable=True),
        sa.Column("step", sa.String(length=120), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("contact_email", sa.String(length=255), nullable=True),
        sa.Column(
            "assigned_to",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("resolution_note", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("closed_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("ticket_key", name="uq_journey_tickets_key"),
    )
    op.create_index("ix_journey_tickets_institution_id", "journey_tickets", ["institution_id"])
    op.create_index("ix_journey_tickets_ticket_key", "journey_tickets", ["ticket_key"])
    op.create_index("ix_journey_tickets_status", "journey_tickets", ["status"])
    op.create_index("ix_journey_tickets_user_id", "journey_tickets", ["user_id"])
    op.create_index("ix_journey_tickets_lab_slug", "journey_tickets", ["lab_slug"])
    op.create_index(
        "ix_journey_tickets_institution_status",
        "journey_tickets",
        ["institution_id", "status", "created_at"],
    )
    op.create_index(
        "ix_journey_tickets_user_created",
        "journey_tickets",
        ["user_id", "created_at"],
    )
    op.create_index(
        "ix_journey_tickets_type_status",
        "journey_tickets",
        ["ticket_type", "status"],
    )


def downgrade() -> None:
    op.drop_table("journey_tickets")
