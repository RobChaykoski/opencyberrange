"""Consolidate legacy inline startup schema changes into Alembic.

Revision ID: 0083_inline_schema_parity
Revises: 0082_external_credentials
Create Date: 2026-12-22

The application lifespan used to run a large block of idempotent ``ALTER
TABLE`` statements on every boot, in every worker. Those statements are moved
here so schema changes run once through the migration graph. Every operation
checks the current catalog before changing it, so this is a no-op on databases
where the old startup block already ran, and still repairs an older restore
that is stamped at this revision.

The revision is additive. On a fresh database the app creates the current ORM
schema with ``create_all`` and stamps this revision as head, so it is skipped.
Downgrade intentionally does not drop these shared legacy columns: they may
have been created by earlier revisions or the old startup path, and leaving
them in place keeps the expand-then-contract compatibility promise.
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0083_inline_schema_parity"
down_revision = "0082_external_credentials"
branch_labels = None
depends_on = None


def _tables(bind) -> set[str]:
    return set(sa.inspect(bind).get_table_names())


def _columns(bind, table: str) -> set[str]:
    return {column["name"] for column in sa.inspect(bind).get_columns(table)}


def _add_column(bind, table: str, name: str, ddl: str, tables: set[str]) -> bool:
    """Add a column when the table exists and the column is missing."""
    if table not in tables or name in _columns(bind, table):
        return False
    op.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")
    return True


def _add_columns(bind, table: str, definitions, tables: set[str]) -> None:
    for name, ddl in definitions:
        _add_column(bind, table, name, ddl, tables)


def upgrade() -> None:
    bind = op.get_bind()
    tables = _tables(bind)
    is_postgres = bind.dialect.name == "postgresql"

    # --- Catalogue and course visibility ---------------------------------
    _add_column(bind, "labs", "is_course_exclusive", "BOOLEAN DEFAULT FALSE", tables)
    _add_column(bind, "labs", "is_course_available", "BOOLEAN DEFAULT FALSE", tables)
    if "labs" in tables and "is_course_available" in _columns(bind, "labs"):
        # Backfill course-exclusive labs on databases that just gained the
        # column; harmless and idempotent on current schemas.
        op.execute(
            "UPDATE labs SET is_course_available = TRUE "
            "WHERE is_course_available IS NULL AND is_course_exclusive = TRUE"
        )
    _add_columns(
        bind,
        "labs",
        (
            ("content_version", "VARCHAR(32)"),
            ("prerequisites", "TEXT"),
            ("mapped_skills", "TEXT"),
            ("assessment_criteria", "TEXT"),
            ("mitre_attack", "TEXT"),
            ("workbook", "VARCHAR(255)"),
            ("chapter_id", "VARCHAR(32)"),
            ("primary_competency", "VARCHAR(64)"),
            ("framework_refs", "TEXT"),
            ("measurable_outcome", "TEXT"),
            ("week", "INTEGER"),
            ("requires_kvm", "BOOLEAN DEFAULT FALSE"),
            ("counts_toward_certificate", "BOOLEAN DEFAULT TRUE NOT NULL"),
        ),
        tables,
    )
    if _add_column(
        bind,
        "labs",
        "visibility",
        "VARCHAR(20) DEFAULT 'public' NOT NULL",
        tables,
    ):
        cols = _columns(bind, "labs")
        if "is_course_exclusive" in cols and "is_course_available" in cols:
            op.execute(
                """
                UPDATE labs SET visibility = CASE
                    WHEN is_course_exclusive = TRUE AND is_course_available = TRUE THEN 'course'
                    WHEN is_course_exclusive = TRUE AND is_course_available = FALSE THEN 'draft'
                    ELSE 'public'
                END
                """
            )
    _add_column(
        bind,
        "labs",
        "created_by",
        "INTEGER REFERENCES users(id) ON DELETE SET NULL",
        tables,
    )
    _add_column(bind, "courses", "is_archived", "BOOLEAN DEFAULT FALSE", tables)

    # --- Lab completion snapshots ----------------------------------------
    _add_columns(
        bind,
        "lab_completions",
        (
            ("competency_model_version", "VARCHAR(32)"),
            ("competency_mapping", "TEXT"),
            ("lab_difficulty_snapshot", "VARCHAR(20)"),
        ),
        tables,
    )

    # --- User profile, privacy, and auth state ---------------------------
    if _add_column(
        bind,
        "users",
        "role",
        "VARCHAR(20) DEFAULT 'student' NOT NULL",
        tables,
    ):
        if "is_admin" in _columns(bind, "users"):
            op.execute("UPDATE users SET role = 'admin' WHERE is_admin = TRUE")
            op.execute("UPDATE users SET role = 'student' WHERE is_admin = FALSE")
    if _add_column(
        bind, "users", "institution_id", "VARCHAR(64) DEFAULT 'default' NOT NULL", tables
    ):
        op.execute(
            "CREATE INDEX IF NOT EXISTS ix_users_institution_id "
            "ON users (institution_id)"
        )
    _add_columns(
        bind,
        "users",
        (
            ("mfa_failed_attempts", "INTEGER NOT NULL DEFAULT 0"),
            ("mfa_last_failed_at", "TIMESTAMP"),
            ("mfa_locked_until", "TIMESTAMP"),
            ("mfa_recovery_generated_at", "TIMESTAMP"),
            ("password_rehashed_at", "TIMESTAMP"),
            ("security_version", "INTEGER NOT NULL DEFAULT 1"),
            ("avatar_data", "TEXT"),
            ("avatar_border_style", "VARCHAR(20) DEFAULT 'solid' NOT NULL"),
            ("avatar_border_color", "VARCHAR(20) DEFAULT 'blue' NOT NULL"),
            ("scoreboard_name_mode", "VARCHAR(20) DEFAULT 'real_name' NOT NULL"),
            ("certificates_public", "BOOLEAN DEFAULT TRUE NOT NULL"),
            ("is_minor", "BOOLEAN DEFAULT FALSE NOT NULL"),
            ("survey_opt_in", "BOOLEAN DEFAULT FALSE NOT NULL"),
            ("survey_opt_in_at", "TIMESTAMP"),
            ("survey_consent_version", "VARCHAR(32)"),
            ("show_hidden_achievements", "BOOLEAN DEFAULT FALSE NOT NULL"),
            ("data_exported_at", "TIMESTAMP"),
            ("equipped_title", "VARCHAR(64)"),
            ("password_login_disabled", "BOOLEAN DEFAULT FALSE NOT NULL"),
            ("email_notifications", "BOOLEAN DEFAULT TRUE NOT NULL"),
            ("email_consent_version", "VARCHAR(32)"),
            ("email_consent_updated_at", "TIMESTAMP"),
            ("login_streak", "INTEGER DEFAULT 0 NOT NULL"),
            ("last_login_day", "DATE"),
            ("age_band", "VARCHAR(16)"),
            ("parental_consent_reference", "VARCHAR(255)"),
            ("parental_consent_recorded_at", "TIMESTAMP"),
            ("privacy_acknowledged_at", "TIMESTAMP"),
        ),
        tables,
    )
    if "users" in tables:
        user_columns = _columns(bind, "users")
        if "is_minor" in user_columns:
            # Safety net for accounts already marked as minors: public
            # scoreboards and public certificate verification stay off.
            op.execute(
                "UPDATE users SET show_on_scoreboard = false, "
                "scoreboard_name_mode = 'anonymous', certificates_public = false "
                "WHERE is_minor = true"
            )
        if is_postgres:
            # Private-by-default also applies to raw inserts and scripts that
            # omit the columns.
            for column, default in (
                ("show_on_scoreboard", "false"),
                ("scoreboard_name_mode", "'anonymous'"),
                ("certificates_public", "false"),
                ("email_notifications", "false"),
            ):
                if column in user_columns:
                    op.execute(
                        f"ALTER TABLE users ALTER COLUMN {column} SET DEFAULT {default}"
                    )

    # --- WireGuard key storage -------------------------------------------
    if "wireguard_configs" in tables:
        wg_columns = {
            column["name"]: column for column in sa.inspect(bind).get_columns("wireguard_configs")
        }
        private_key = wg_columns.get("private_key")
        if private_key is not None and "100" in str(private_key.get("type")):
            if is_postgres:
                op.execute(
                    "ALTER TABLE wireguard_configs "
                    "ALTER COLUMN private_key TYPE VARCHAR(256)"
                )

    # --- Achievement studio metadata -------------------------------------
    _add_columns(
        bind,
        "custom_achievements",
        (
            ("group_key", "VARCHAR(30) DEFAULT 'custom' NOT NULL"),
            ("tier", "VARCHAR(20) DEFAULT 'bronze' NOT NULL"),
            ("difficulty", "VARCHAR(20) DEFAULT 'standard' NOT NULL"),
            ("points", "INTEGER DEFAULT 10 NOT NULL"),
        ),
        tables,
    )

    # --- Competitions and events -----------------------------------------
    _add_columns(
        bind,
        "competitions",
        (
            ("experience_key", "VARCHAR(40)"),
            ("is_archived", "BOOLEAN DEFAULT FALSE NOT NULL"),
            ("logo_data", "TEXT"),
        ),
        tables,
    )
    _add_columns(
        bind,
        "competition_sponsors",
        (
            ("logo_data", "TEXT"),
            ("website_url", "VARCHAR(500)"),
        ),
        tables,
    )
    _add_column(
        bind,
        "competition_participants",
        "source",
        "VARCHAR(20) DEFAULT 'opt_in' NOT NULL",
        tables,
    )

    # --- Other additive columns ------------------------------------------
    _add_column(bind, "exercise_pulse_surveys", "topic_interest", "VARCHAR(50)", tables)
    _add_column(bind, "assignments", "start_date", "TIMESTAMP", tables)
    _add_column(bind, "course_lab_assignments", "display_name", "VARCHAR(255)", tables)
    _add_column(
        bind,
        "tracks",
        "sequential",
        "BOOLEAN DEFAULT TRUE NOT NULL",
        tables,
    )
    _add_column(bind, "lab_sessions", "rangebox_enabled", "BOOLEAN DEFAULT FALSE", tables)

    # --- Global achievements can be awarded outside a course -------------
    if "achievements" in tables and is_postgres:
        ach_columns = {
            column["name"]: column for column in sa.inspect(bind).get_columns("achievements")
        }
        course_id = ach_columns.get("course_id")
        if course_id is not None and not course_id.get("nullable", True):
            op.execute(
                "ALTER TABLE achievements ALTER COLUMN course_id DROP NOT NULL"
            )


def downgrade() -> None:
    # Parity consolidation: these columns may be owned by earlier revisions or
    # the legacy startup path, and are backwards-compatible additions. Do not
    # drop shared schema on rollback; contract changes need their own revision.
    pass
