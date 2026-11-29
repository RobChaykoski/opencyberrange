"""Create research request and approval tables (6.5).

Revision ID: 0072_research_requests
Revises: 0071_evidence_contract
Create Date: 2026-11-29
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0072_research_requests"
down_revision: Union[str, None] = "0071_evidence_contract"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "research_requests" not in tables:
        op.create_table(
            "research_requests",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "institution_id",
                sa.String(length=64),
                nullable=False,
                server_default="default",
            ),
            sa.Column("title", sa.String(length=200), nullable=False),
            sa.Column("investigator_name", sa.String(length=120), nullable=False),
            sa.Column(
                "investigator_institution", sa.String(length=160), nullable=True
            ),
            sa.Column("purpose", sa.Text(), nullable=False),
            sa.Column("ethics_reference", sa.String(length=80), nullable=False),
            sa.Column("courses_json", sa.Text(), nullable=False, server_default="[]"),
            sa.Column(
                "data_fields_json", sa.Text(), nullable=False, server_default="[]"
            ),
            sa.Column(
                "excluded_fields_json", sa.Text(), nullable=False, server_default="[]"
            ),
            sa.Column("deidentification", sa.Text(), nullable=True),
            sa.Column(
                "retention_months", sa.Integer(), nullable=False, server_default="24"
            ),
            sa.Column(
                "storage",
                sa.String(length=160),
                nullable=False,
                server_default="research-clean-room",
            ),
            sa.Column(
                "access_model",
                sa.String(length=24),
                nullable=False,
                server_default="clean_room",
            ),
            sa.Column(
                "output_controls_json", sa.Text(), nullable=False, server_default="{}"
            ),
            sa.Column("publication", sa.Text(), nullable=True),
            sa.Column("withdrawal", sa.Text(), nullable=True),
            sa.Column(
                "status",
                sa.String(length=16),
                nullable=False,
                server_default="draft",
            ),
            sa.Column(
                "created_by_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
        )
        op.create_index(
            "ix_research_requests_institution_id",
            "research_requests",
            ["institution_id"],
        )
        op.create_index("ix_research_requests_status", "research_requests", ["status"])
        op.create_index(
            "ix_research_requests_status_created",
            "research_requests",
            ["status", "created_at"],
        )

    if "research_approvals" not in tables:
        op.create_table(
            "research_approvals",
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
                "course_id",
                sa.Integer(),
                sa.ForeignKey("courses.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("actor_type", sa.String(length=16), nullable=False),
            sa.Column(
                "actor_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "decision",
                sa.String(length=16),
                nullable=False,
                server_default="pending",
            ),
            sa.Column("note", sa.String(length=500), nullable=True),
            sa.Column(
                "guardian_required", sa.Integer(), nullable=False, server_default="0"
            ),
            sa.Column("decided_at", sa.DateTime(), nullable=True),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
        )
        op.create_index(
            "ix_research_approvals_institution_id",
            "research_approvals",
            ["institution_id"],
        )
        op.create_index(
            "ix_research_approvals_request_id", "research_approvals", ["request_id"]
        )
        op.create_index(
            "ix_research_approvals_course_id", "research_approvals", ["course_id"]
        )
        op.create_index(
            "ix_research_approvals_actor_id", "research_approvals", ["actor_id"]
        )
        op.create_unique_constraint(
            "uq_research_approval_actor_course",
            "research_approvals",
            ["request_id", "course_id", "actor_type", "actor_id"],
        )
        op.create_index(
            "ix_research_approvals_request_course",
            "research_approvals",
            ["request_id", "course_id"],
        )


def downgrade() -> None:
    op.drop_table("research_approvals")
    op.drop_table("research_requests")
