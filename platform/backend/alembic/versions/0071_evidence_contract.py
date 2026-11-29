"""Add evidence provenance and the per-course data contract (6.5).

Revision ID: 0071_evidence_contract
Revises: 0070_lab_submissions
Create Date: 2026-11-29

Additive: existing evidence rows default to purpose ``grading``, sensitivity
``course``, retention ``course``, destination ``[]``, and mode ``A``. New tables
record the course contract, the learner's consent per contract version, and an
append-only consent history.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0071_evidence_contract"
down_revision: Union[str, None] = "0070_lab_submissions"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

EVIDENCE_COLUMNS = {
    "course_id": sa.Column("course_id", sa.Integer(), nullable=True),
    "purpose": sa.Column(
        "purpose", sa.String(length=32), nullable=False, server_default="grading"
    ),
    "sensitivity": sa.Column(
        "sensitivity", sa.String(length=16), nullable=False, server_default="course"
    ),
    "retention_policy": sa.Column(
        "retention_policy",
        sa.String(length=32),
        nullable=False,
        server_default="course",
    ),
    "destination_json": sa.Column(
        "destination_json", sa.Text(), nullable=False, server_default="[]"
    ),
    "data_mode": sa.Column(
        "data_mode", sa.String(length=1), nullable=False, server_default="A"
    ),
}


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "evidence_records" in tables:
        existing = {column["name"] for column in inspector.get_columns("evidence_records")}
        for name, column in EVIDENCE_COLUMNS.items():
            if name not in existing:
                op.add_column("evidence_records", column)

    if "course_data_contracts" not in tables:
        op.create_table(
            "course_data_contracts",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "institution_id",
                sa.String(length=64),
                nullable=False,
                server_default="default",
            ),
            sa.Column(
                "course_id",
                sa.Integer(),
                sa.ForeignKey("courses.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("version", sa.String(length=16), nullable=False),
            sa.Column(
                "supported_modes_json",
                sa.Text(),
                nullable=False,
                server_default='["A"]',
            ),
            sa.Column(
                "default_mode", sa.String(length=1), nullable=False, server_default="A"
            ),
            sa.Column(
                "required_processing_json",
                sa.Text(),
                nullable=False,
                server_default="[]",
            ),
            sa.Column(
                "optional_processing_json",
                sa.Text(),
                nullable=False,
                server_default="[]",
            ),
            sa.Column(
                "unsupported_consequences_json",
                sa.Text(),
                nullable=False,
                server_default="{}",
            ),
            sa.Column("published_at", sa.DateTime(), nullable=True),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
        )
        op.create_index(
            "ix_course_data_contracts_institution_id",
            "course_data_contracts",
            ["institution_id"],
        )
        op.create_index(
            "ix_course_data_contracts_course_id",
            "course_data_contracts",
            ["course_id"],
        )
        op.create_unique_constraint(
            "uq_course_data_contract_version",
            "course_data_contracts",
            ["course_id", "version"],
        )
        op.create_index(
            "ix_course_data_contract_course_published",
            "course_data_contracts",
            ["course_id", "published_at"],
        )

    if "learner_consents" not in tables:
        op.create_table(
            "learner_consents",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "institution_id",
                sa.String(length=64),
                nullable=False,
                server_default="default",
            ),
            sa.Column(
                "learner_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "course_id",
                sa.Integer(),
                sa.ForeignKey("courses.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("contract_version", sa.String(length=16), nullable=False),
            sa.Column(
                "mode", sa.String(length=1), nullable=False, server_default="A"
            ),
            sa.Column(
                "purposes_json", sa.Text(), nullable=False, server_default="{}"
            ),
            sa.Column("granted_at", sa.DateTime(), nullable=False),
            sa.Column("withdrawn_at", sa.DateTime(), nullable=True),
            sa.Column(
                "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
            ),
        )
        op.create_index(
            "ix_learner_consents_institution_id", "learner_consents", ["institution_id"]
        )
        op.create_index("ix_learner_consents_learner_id", "learner_consents", ["learner_id"])
        op.create_index("ix_learner_consents_course_id", "learner_consents", ["course_id"])
        op.create_unique_constraint(
            "uq_learner_consent_course_version",
            "learner_consents",
            ["learner_id", "course_id", "contract_version"],
        )
        op.create_index(
            "ix_learner_consent_course_mode", "learner_consents", ["course_id", "mode"]
        )

    if "consent_events" in tables:
        existing_columns = {
            column["name"] for column in inspector.get_columns("consent_events")
        }
        if "detail_json" not in existing_columns:
            op.add_column(
                "consent_events",
                sa.Column(
                    "detail_json", sa.Text(), nullable=False, server_default="{}"
                ),
            )

    if "evidence_records" in tables:
        existing_indexes = {
            index["name"] for index in inspector.get_indexes("evidence_records")
        }
        if "ix_evidence_records_course_id" not in existing_indexes:
            op.create_index(
                "ix_evidence_records_course_id", "evidence_records", ["course_id"]
            )
        if "ix_evidence_records_retention_policy" not in existing_indexes:
            op.create_index(
                "ix_evidence_records_retention_policy",
                "evidence_records",
                ["retention_policy"],
            )


def downgrade() -> None:
    op.drop_table("learner_consents")
    op.drop_table("course_data_contracts")
    for name in EVIDENCE_COLUMNS:
        op.drop_column("evidence_records", name)
    op.drop_column("consent_events", "detail_json")
