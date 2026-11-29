"""Create campaign state tables (7.2).

Revision ID: 0073_campaign_state
Revises: 0072_research_requests
Create Date: 2026-11-29
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0073_campaign_state"
down_revision: Union[str, None] = "0072_research_requests"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())

    if "campaign_instances" not in tables:
        op.create_table(
            "campaign_instances",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "institution_id",
                sa.String(length=64),
                nullable=False,
                server_default="default",
            ),
            sa.Column("campaign_id", sa.String(length=64), nullable=False),
            sa.Column(
                "learner_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "status",
                sa.String(length=16),
                nullable=False,
                server_default="active",
            ),
            sa.Column("current_stage", sa.String(length=64), nullable=True),
            sa.Column(
                "started_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
            sa.Column("completed_at", sa.DateTime(), nullable=True),
        )
        op.create_index(
            "ix_campaign_instances_institution_id", "campaign_instances", ["institution_id"]
        )
        op.create_index(
            "ix_campaign_instances_campaign_id", "campaign_instances", ["campaign_id"]
        )
        op.create_index(
            "ix_campaign_instances_learner_id", "campaign_instances", ["learner_id"]
        )
        op.create_index("ix_campaign_instances_status", "campaign_instances", ["status"])
        op.create_index(
            "ix_campaign_instance_learner_campaign",
            "campaign_instances",
            ["learner_id", "campaign_id"],
        )

    if "campaign_artifacts" not in tables:
        op.create_table(
            "campaign_artifacts",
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
            sa.Column("artifact_type", sa.String(length=64), nullable=False),
            sa.Column("competency", sa.String(length=32), nullable=True),
            sa.Column(
                "evidence_id",
                sa.Integer(),
                sa.ForeignKey("evidence_records.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "source_lab_id",
                sa.Integer(),
                sa.ForeignKey("labs.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "status",
                sa.String(length=16),
                nullable=False,
                server_default="submitted",
            ),
            sa.Column(
                "payload_json", sa.Text(), nullable=False, server_default="{}"
            ),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
            sa.Column("accepted_at", sa.DateTime(), nullable=True),
        )
        op.create_index(
            "ix_campaign_artifacts_instance_id", "campaign_artifacts", ["instance_id"]
        )
        op.create_index(
            "ix_campaign_artifacts_artifact_type", "campaign_artifacts", ["artifact_type"]
        )
        op.create_index(
            "ix_campaign_artifacts_evidence_id", "campaign_artifacts", ["evidence_id"]
        )
        op.create_index(
            "ix_campaign_artifact_instance_type_status",
            "campaign_artifacts",
            ["instance_id", "artifact_type", "status"],
        )

    if "campaign_state" not in tables:
        op.create_table(
            "campaign_state",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "instance_id",
                sa.Integer(),
                sa.ForeignKey("campaign_instances.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("entity", sa.String(length=32), nullable=False),
            sa.Column("field", sa.String(length=64), nullable=False),
            sa.Column("value", sa.String(length=255), nullable=True),
            sa.Column(
                "updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
        )
        op.create_index("ix_campaign_state_instance_id", "campaign_state", ["instance_id"])
        op.create_unique_constraint(
            "uq_campaign_state_field", "campaign_state", ["instance_id", "entity", "field"]
        )

    if "campaign_events" not in tables:
        op.create_table(
            "campaign_events",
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
            sa.Column("action", sa.String(length=32), nullable=False),
            sa.Column("detail_json", sa.Text(), nullable=False, server_default="{}"),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
        )
        op.create_index(
            "ix_campaign_events_instance_id", "campaign_events", ["instance_id"]
        )
        op.create_index(
            "ix_campaign_event_instance_time",
            "campaign_events",
            ["instance_id", "created_at"],
        )

    if "campaign_questions" not in tables:
        op.create_table(
            "campaign_questions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "instance_id",
                sa.Integer(),
                sa.ForeignKey("campaign_instances.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("question", sa.Text(), nullable=False),
            sa.Column(
                "created_by_lab_id",
                sa.Integer(),
                sa.ForeignKey("labs.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "resolution_lab_id",
                sa.Integer(),
                sa.ForeignKey("labs.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "status",
                sa.String(length=16),
                nullable=False,
                server_default="open",
            ),
            sa.Column(
                "required_evidence_json",
                sa.Text(),
                nullable=False,
                server_default="[]",
            ),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
            sa.Column("resolved_at", sa.DateTime(), nullable=True),
        )
        op.create_index(
            "ix_campaign_questions_instance_id", "campaign_questions", ["instance_id"]
        )
        op.create_index("ix_campaign_questions_status", "campaign_questions", ["status"])


def downgrade() -> None:
    op.drop_table("campaign_questions")
    op.drop_table("campaign_events")
    op.drop_table("campaign_state")
    op.drop_table("campaign_artifacts")
    op.drop_table("campaign_instances")
