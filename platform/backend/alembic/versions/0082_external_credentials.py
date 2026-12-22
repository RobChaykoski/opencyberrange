"""Add learner-supplied external credentials.

Revision ID: 0082_external_credentials
Revises: 0081_webauthn
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0082_external_credentials"
down_revision = "0081_webauthn"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())
    if "external_credentials" not in existing:
        op.create_table(
            "external_credentials",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column(
                "institution_id",
                sa.String(length=64),
                nullable=False,
                server_default=sa.text("'default'"),
            ),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("title", sa.String(length=160), nullable=False),
            sa.Column("issuer", sa.String(length=160), nullable=False),
            sa.Column(
                "credential_type",
                sa.String(length=32),
                nullable=False,
                server_default=sa.text("'course'"),
            ),
            sa.Column("opportunity_id", sa.String(length=80), nullable=True),
            sa.Column("subject", sa.String(length=64), nullable=True),
            sa.Column("credential_id", sa.String(length=160), nullable=True),
            sa.Column("credential_url", sa.String(length=500), nullable=True),
            sa.Column("earned_at", sa.Date(), nullable=True),
            sa.Column("expires_at", sa.Date(), nullable=True),
            sa.Column("notes", sa.Text(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
        )
    indexes = {
        row[1]
        for row in bind.execute(
            sa.text(
                "SELECT tablename, indexname FROM pg_indexes "
                "WHERE schemaname = 'public' AND tablename = 'external_credentials'"
            )
        ).all()
    } if bind.dialect.name == "postgresql" else set()
    wanted = {
        "ix_external_credentials_institution_id": ["institution_id"],
        "ix_external_credentials_user_id": ["user_id"],
        "ix_external_credentials_opportunity_id": ["opportunity_id"],
        "ix_external_credentials_subject": ["subject"],
        "ix_external_credentials_user_earned": ["user_id", "earned_at"],
    }
    for name, columns in wanted.items():
        if name not in indexes:
            op.create_index(name, "external_credentials", columns)


def downgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())
    if "external_credentials" in existing:
        op.drop_index("ix_external_credentials_user_earned", table_name="external_credentials")
        op.drop_index("ix_external_credentials_subject", table_name="external_credentials")
        op.drop_index("ix_external_credentials_opportunity_id", table_name="external_credentials")
        op.drop_index("ix_external_credentials_user_id", table_name="external_credentials")
        op.drop_index("ix_external_credentials_institution_id", table_name="external_credentials")
        op.drop_table("external_credentials")
