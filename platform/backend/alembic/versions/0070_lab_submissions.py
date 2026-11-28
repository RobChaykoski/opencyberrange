"""Create the lab evidence submission table.

Revision ID: 0070_lab_submissions
Revises: 0069_redact_tester_flags
Create Date: 2026-11-28

One row per learner per lab collects the reasoning the automated sample check
cannot grade: notebook, timeline, findings, detection rule, and ATT&CK mapping.
The flag stays a separate solvability check, so this table is additive and
nothing reads it until a lab opts in via ``analyst_finding_required``.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0070_lab_submissions"
down_revision: Union[str, None] = "0069_redact_tester_flags"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "lab_submissions" in tables:
        return

    op.create_table(
        "lab_submissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "lab_id",
            sa.Integer(),
            sa.ForeignKey("labs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "session_id",
            sa.Integer(),
            sa.ForeignKey("lab_sessions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "status",
            sa.String(length=16),
            nullable=False,
            server_default="draft",
        ),
        sa.Column("verdict", sa.String(length=64), nullable=True),
        sa.Column("confidence", sa.String(length=10), nullable=True),
        sa.Column("notebook_json", sa.Text(), nullable=True),
        sa.Column("timeline_json", sa.Text(), nullable=True),
        sa.Column("findings_json", sa.Text(), nullable=True),
        sa.Column("detection_text", sa.Text(), nullable=True),
        sa.Column("attack_mapping_json", sa.Text(), nullable=True),
        sa.Column(
            "attempt_count",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column("submitted_at", sa.DateTime(), nullable=True),
        sa.Column(
            "graded_by_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("graded_at", sa.DateTime(), nullable=True),
        sa.Column("score", sa.Integer(), nullable=True),
        sa.Column("feedback", sa.Text(), nullable=True),
        sa.UniqueConstraint(
            "user_id", "lab_id", name="uq_lab_submission_user_lab"
        ),
    )
    op.create_index(
        "ix_lab_submissions_lab_id", "lab_submissions", ["lab_id"]
    )
    op.create_index(
        "ix_lab_submissions_status", "lab_submissions", ["status"]
    )
    op.create_index(
        "ix_lab_submissions_lab_status", "lab_submissions", ["lab_id", "status"]
    )


def downgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "lab_submissions" in tables:
        op.drop_table("lab_submissions")
