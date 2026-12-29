"""Tenant columns, derivation triggers, and row-level security.

The Authorization Service is the first line of tenant defence. This module is
the database backstop for the tenant-owned tables that hold learner records:
an institution's rows are invisible to another institution even if a future
query forgets the service check.

Two rules make the rollout safe:

* an ``institution_id`` is derived from the owning user/course by a trigger, so
  a client cannot choose a tenant;
* background jobs and startup code run as the system principal, while an
  unauthenticated HTTP request sees only the default institution.
"""

from __future__ import annotations

import logging

from sqlalchemy import text

logger = logging.getLogger(__name__)

# table -> (owner column, optional course column)
#
# Only learner/user-owned records are listed here. Authentication tables
# (sessions, refresh tokens, SSO tickets, RBAC roles), secrets (WireGuard keys,
# service credentials), and platform operations (security events, audit,
# break-glass, settings changes) are deliberately excluded: they are read
# before a tenant context exists, are global by design, or have their own
# controls. Course-owned content tables without a user owner (cohorts,
# assignments, requirements, attachments, report exports) remain service- and
# course-scoped; see docs/TENANT-ISOLATION-STATUS.md for the classification.
TENANT_TABLES: dict[str, dict] = {
    "courses": {"owner": "instructor_id", "course": None},
    "course_enrollments": {"owner": "user_id", "course": "course_id"},
    "lab_sessions": {"owner": "user_id", "course": None},
    "lab_completions": {"owner": "user_id", "course": None},
    "achievements": {"owner": "user_id", "course": "course_id"},
    "learner_snapshots": {"owner": "user_id", "course": None},
    "portfolio_share_tokens": {"owner": "user_id", "course": None},
    "dna_evidence_records": {"owner": "learner_id", "course": None},
    "dna_snapshots": {"owner": "learner_id", "course": None},
    # Legacy learner-owned tables migrated in 0041.
    "flag_attempts": {"owner": "user_id", "course": None},
    "review_requests": {"owner": "user_id", "course": "course_id"},
    "survey_responses": {"owner": "user_id", "course": "course_id"},
    "user_accommodations": {"owner": "user_id", "course": None},
    "accommodation_events": {"owner": "user_id", "course": None},
    "exercise_quiz_attempts": {"owner": "user_id", "course": "course_id"},
    "exercise_quiz_feedback": {"owner": "user_id", "course": "course_id"},
    "exercise_reactions": {"owner": "user_id", "course": "course_id"},
    "exercise_pulse_surveys": {"owner": "user_id", "course": "course_id"},
    "course_feedback": {"owner": "author_id", "course": "course_id"},
    "course_completion_resets": {"owner": "user_id", "course": "course_id"},
    "course_cohort_members": {"owner": "user_id", "course": None},
    "course_staff": {"owner": "user_id", "course": "course_id"},
    "quiz_attempts": {"owner": "user_id", "course": None},
    "open_badge_credentials": {"owner": "user_id", "course": None},
    "lti_scores": {"owner": "user_id", "course": None},
    "activity_events": {"owner": "actor_id", "course": None},
    "readiness_student_notes": {"owner": "learner_id", "course": "course_id"},
    "readiness_lab_reviews": {"owner": "owner_id", "course": "course_id"},
    # Release 6 evidence ledger. The record owns the tenant; links and reviews
    # derive it from the evidence record so a client cannot choose a tenant.
    "evidence_records": {"owner": "learner_id", "course": None},
    "external_credentials": {"owner": "user_id", "course": None},
    "workbook_answers": {"owner": "user_id", "course": None},
    "learner_journeys": {"owner": "user_id", "course": None},
    "impact_contributions": {"owner": "user_id", "course": None},
    "stewardship_events": {"owner": "user_id", "course": None},
    "achievement_awards": {"owner": "user_id", "course": None},
    "practice_sessions": {"owner": "user_id", "course": None},
    "capstone_plans": {"owner": "owner_id", "course": None},
    # Support tickets name a learner. The tenant derives from that learner so a
    # client cannot choose it; the admin support queue reads them as
    # system_admin. Rows created before this entry keep the column default and
    # are visible only to that admin view.
    "journey_tickets": {"owner": "user_id", "course": None},
    "competency_contract_reviews": {"owner": "reviewer_id", "course": None},
    "practice_session_questions": {"parent": ("practice_sessions", "session_id")},
    "evidence_appeals": {"owner": "learner_id", "course": None},
    "evidence_competencies": {"parent": ("evidence_records", "evidence_id")},
    "evidence_reviews": {"parent": ("evidence_records", "evidence_id")},
    # Course-owned content. There is no user owner: the tenant derives from the
    # course, so a client cannot choose it.
    "course_cohorts": {"owner": None, "course": "course_id"},
    "course_lab_assignments": {"owner": None, "course": "course_id"},
    "course_requirements": {"owner": None, "course": "course_id"},
    "survey_attachments": {"owner": None, "course": "course_id"},
    "exercise_sets": {"owner": None, "course": "course_id"},
    "report_exports": {"owner": None, "course": "course_id"},
}

_RLS_USING = (
    "current_setting('ocr.system_admin', true) = 'true' "
    "OR institution_id IS NULL "
    "OR institution_id = NULLIF(current_setting('ocr.institution_id', true), '')"
)


def _table_exists(conn, table: str) -> bool:
    """True when the table exists.

    Migrations import the live ``TENANT_TABLES`` map, so an early revision must
    skip tables that a later revision has not created yet. Without this check a
    fresh database would fail at the first tenant migration.
    """
    try:
        return (
            conn.execute(
                text("SELECT to_regclass(:name)"), {"name": f"public.{table}"}
            ).scalar()
            is not None
        )
    except Exception:  # pragma: no cover - dialect without to_regclass
        return True


def _owner_function(table: str, spec: dict) -> str:
    function = f"ocr_{table}_tenant()"
    parent = spec.get("parent")
    if parent:
        parent_table, parent_column = parent
        body = f"""
        SELECT institution_id INTO NEW.institution_id
          FROM {parent_table} WHERE id = NEW.{parent_column};
        """
    else:
        owner = str(spec["owner"]) if spec.get("owner") else None
        course = spec.get("course")
        if course and owner:
            body = f"""
            SELECT institution_id INTO NEW.institution_id
              FROM courses WHERE id = NEW.{course};
            IF NEW.institution_id IS NULL OR NEW.institution_id = '' THEN
              SELECT institution_id INTO NEW.institution_id
                FROM users WHERE id = NEW.{owner};
            END IF;
            """
        elif course:
            body = f"""
            SELECT institution_id INTO NEW.institution_id
              FROM courses WHERE id = NEW.{course};
            """
        elif owner:
            body = f"""
            SELECT institution_id INTO NEW.institution_id
              FROM users WHERE id = NEW.{owner};
            """
        else:  # pragma: no cover - guarded by the table map
            raise ValueError(f"{table} needs an owner, course, or parent")
    return f"""
    CREATE OR REPLACE FUNCTION {function}
    RETURNS trigger AS $$
    BEGIN
        {body}
        IF NEW.institution_id IS NULL OR NEW.institution_id = '' THEN
            NEW.institution_id := 'default';
        END IF;
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;
    """


def ensure_tenant_schema(conn) -> None:
    """Add columns, backfill them, and install derivation triggers."""
    if conn.dialect.name != "postgresql":
        return
    for table, spec in TENANT_TABLES.items():
        if not _table_exists(conn, table):
            logger.info("Tenant schema skipped for absent table %s", table)
            continue
        parent = spec.get("parent")
        course = spec.get("course")
        owner = str(spec["owner"]) if spec.get("owner") else None
        if parent and not _table_exists(conn, parent[0]):
            logger.info(
                "Tenant schema skipped for %s: parent %s is absent",
                table,
                parent[0],
            )
            continue
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS "
                "institution_id VARCHAR(64)"
            )
        )
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"ALTER TABLE {table} ALTER COLUMN institution_id "
                "SET DEFAULT 'default'"
            )
        )
        if parent:
            parent_table, parent_column = parent
            conn.execute(
                text(  # sql-safe: fixed or validated schema identifiers
                    f"UPDATE {table} AS t SET institution_id = p.institution_id "
                    f"FROM {parent_table} p WHERE p.id = t.{parent_column} "
                    "AND (t.institution_id IS NULL OR t.institution_id = '')"
                )
            )
        elif course:
            conn.execute(
                text(  # sql-safe: fixed or validated schema identifiers
                    f"UPDATE {table} AS t SET institution_id = c.institution_id "
                    f"FROM courses c WHERE c.id = t.{course} "
                    "AND (t.institution_id IS NULL OR t.institution_id = '')"
                )
            )
        if owner:
            conn.execute(
                text(  # sql-safe: fixed or validated schema identifiers
                    f"UPDATE {table} AS t SET institution_id = u.institution_id "
                    f"FROM users u WHERE u.id = t.{owner} "
                    "AND (t.institution_id IS NULL OR t.institution_id = '')"
                )
            )
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"UPDATE {table} SET institution_id = 'default' "
                "WHERE institution_id IS NULL OR institution_id = ''"
            )
        )
        conn.execute(
            text(f"ALTER TABLE {table} ALTER COLUMN institution_id SET NOT NULL")  # sql-safe: fixed or validated schema identifiers
        )
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"CREATE INDEX IF NOT EXISTS ix_{table}_institution_id "
                f"ON {table} (institution_id)"
            )
        )
        conn.execute(text(_owner_function(table, spec)))
        conn.execute(text(f"DROP TRIGGER IF EXISTS ocr_{table}_tenant ON {table}"))  # sql-safe: fixed or validated schema identifiers
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"CREATE TRIGGER ocr_{table}_tenant "
                f"BEFORE INSERT OR UPDATE ON {table} "
                f"FOR EACH ROW EXECUTE FUNCTION ocr_{table}_tenant()"
            )
        )
    logger.info("Tenant columns and derivation triggers ready (%d tables)", len(TENANT_TABLES))


def ensure_tenant_rls(conn) -> None:
    """Enable forced RLS and tenant policies on every tenant-owned table."""
    if conn.dialect.name != "postgresql":
        return
    for table in TENANT_TABLES:
        if not _table_exists(conn, table):
            continue
        conn.execute(text(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY"))  # sql-safe: fixed or validated schema identifiers
        conn.execute(text(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY"))  # sql-safe: fixed or validated schema identifiers
        for suffix in ("select", "insert", "update", "delete"):
            conn.execute(
                text(f"DROP POLICY IF EXISTS {table}_tenant_{suffix} ON {table}")  # sql-safe: fixed or validated schema identifiers
            )
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"CREATE POLICY {table}_tenant_select ON {table} "
                f"FOR SELECT USING ({_RLS_USING})"
            )
        )
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"CREATE POLICY {table}_tenant_insert ON {table} "
                f"FOR INSERT WITH CHECK ({_RLS_USING})"
            )
        )
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"CREATE POLICY {table}_tenant_update ON {table} "
                f"FOR UPDATE USING ({_RLS_USING}) WITH CHECK ({_RLS_USING})"
            )
        )
        conn.execute(
            text(  # sql-safe: fixed or validated schema identifiers
                f"CREATE POLICY {table}_tenant_delete ON {table} "
                f"FOR DELETE USING ({_RLS_USING})"
            )
        )
    logger.info("Tenant row-level security enabled (%d tables)", len(TENANT_TABLES))


def apply(engine) -> None:
    """Apply columns, triggers, and RLS in one transaction."""
    if engine.dialect.name != "postgresql":
        return
    with engine.begin() as conn:
        ensure_tenant_schema(conn)
        ensure_tenant_rls(conn)
