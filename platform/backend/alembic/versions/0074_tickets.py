"""Create ticket and capacity tables (7.3).

Revision ID: 0074_tickets
Revises: 0073_campaign_state
Create Date: 2026-11-29
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0074_tickets"
down_revision: Union[str, None] = "0073_campaign_state"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())

    if "campaign_tickets" not in tables:
        op.create_table(
            "campaign_tickets",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "institution_id",
                sa.String(length=64),
                nullable=False,
                server_default="default",
            ),
            sa.Column(
                "instance_id",
                sa.Integer(),
                sa.ForeignKey("campaign_instances.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("ticket_key", sa.String(length=64), nullable=False),
            sa.Column("title", sa.String(length=160), nullable=False),
            sa.Column("ticket_type", sa.String(length=32), nullable=False),
            sa.Column(
                "priority", sa.String(length=16), nullable=False, server_default="medium"
            ),
            sa.Column("effort", sa.Integer(), nullable=False),
            sa.Column("stage", sa.String(length=64), nullable=True),
            sa.Column(
                "status", sa.String(length=16), nullable=False, server_default="accepted"
            ),
            sa.Column("outcome", sa.String(length=16), nullable=True),
            sa.Column(
                "origin_question_id",
                sa.Integer(),
                sa.ForeignKey("campaign_questions.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "accepted_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
            sa.Column("closed_at", sa.DateTime(), nullable=True),
        )
        op.create_index(
            "ix_campaign_tickets_institution_id", "campaign_tickets", ["institution_id"]
        )
        op.create_index(
            "ix_campaign_tickets_instance_id", "campaign_tickets", ["instance_id"]
        )
        op.create_index("ix_campaign_tickets_status", "campaign_tickets", ["status"])
        op.create_unique_constraint(
            "uq_campaign_ticket_key", "campaign_tickets", ["instance_id", "ticket_key"]
        )
        op.create_index(
            "ix_campaign_ticket_instance_status",
            "campaign_tickets",
            ["instance_id", "status"],
        )

    if "capacity_ledger" not in tables:
        op.create_table(
            "capacity_ledger",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "institution_id",
                sa.String(length=64),
                nullable=False,
                server_default="default",
            ),
            sa.Column(
                "instance_id",
                sa.Integer(),
                sa.ForeignKey("campaign_instances.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "ticket_id",
                sa.Integer(),
                sa.ForeignKey("campaign_tickets.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("delta", sa.Integer(), nullable=False),
            sa.Column("reason", sa.String(length=32), nullable=False),
            sa.Column(
                "effective_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
        )
        op.create_index(
            "ix_capacity_ledger_instance_id", "capacity_ledger", ["instance_id"]
        )
        op.create_index("ix_capacity_ledger_ticket_id", "capacity_ledger", ["ticket_id"])
        op.create_index(
            "ix_capacity_ledger_instance_time",
            "capacity_ledger",
            ["instance_id", "effective_at"],
        )


def downgrade() -> None:
    op.drop_table("capacity_ledger")
    op.drop_table("campaign_tickets")
