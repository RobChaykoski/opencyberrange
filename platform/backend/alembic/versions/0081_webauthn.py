"""Add passkey credentials and WebAuthn challenges.

Revision ID: 0081_webauthn
Revises: 0080_beginning_level_names
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0081_webauthn"
down_revision = "0080_beginning_level_names"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())

    # Startup create_all can create these tables before this revision runs, so
    # every create is guarded (the same pattern as 0045_nice_framework).
    if "webauthn_credentials" not in existing:
        op.create_table(
            "webauthn_credentials",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("credential_id", sa.LargeBinary(), nullable=False, unique=True),
            sa.Column("public_key", sa.LargeBinary(), nullable=False),
            sa.Column("sign_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("transports", sa.Text(), nullable=True),
            sa.Column("aaguid", sa.String(length=64), nullable=True),
            sa.Column("label", sa.String(length=80), nullable=False, server_default=sa.text("'Passkey'")),
            sa.Column("backup_eligible", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("backup_state", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("last_used_at", sa.DateTime(), nullable=True),
            sa.Column("disabled_at", sa.DateTime(), nullable=True),
        )
        op.create_index(
            "ix_webauthn_credentials_user_id",
            "webauthn_credentials",
            ["user_id"],
        )
        op.create_index(
            "ix_webauthn_credentials_user_active",
            "webauthn_credentials",
            ["user_id", "disabled_at"],
        )

    if "webauthn_challenges" not in existing:
        op.create_table(
            "webauthn_challenges",
            sa.Column("id", sa.String(length=36), primary_key=True),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=True,
            ),
            sa.Column("session_id", sa.String(length=36), nullable=True),
            sa.Column("purpose", sa.String(length=16), nullable=False),
            sa.Column("challenge", sa.LargeBinary(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("expires_at", sa.DateTime(), nullable=False),
            sa.Column("consumed_at", sa.DateTime(), nullable=True),
        )
        op.create_index(
            "ix_webauthn_challenges_user_id",
            "webauthn_challenges",
            ["user_id"],
        )
        op.create_index(
            "ix_webauthn_challenges_expires_at",
            "webauthn_challenges",
            ["expires_at"],
        )


def downgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())
    if "webauthn_challenges" in existing:
        op.drop_index("ix_webauthn_challenges_expires_at", table_name="webauthn_challenges")
        op.drop_index("ix_webauthn_challenges_user_id", table_name="webauthn_challenges")
        op.drop_table("webauthn_challenges")
    if "webauthn_credentials" in existing:
        op.drop_index("ix_webauthn_credentials_user_active", table_name="webauthn_credentials")
        op.drop_index("ix_webauthn_credentials_user_id", table_name="webauthn_credentials")
        op.drop_table("webauthn_credentials")
