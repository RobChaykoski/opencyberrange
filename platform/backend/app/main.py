"""
SWOCTS Cyber Range - Main Application (powered by OpenCyberRange)
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import os
import time
import uuid
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.exc import (
    IntegrityError,
    OperationalError,
    ProgrammingError,
    TimeoutError as SQLAlchemyTimeoutError,
)

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.database import engine, schema_engine, Base, SessionLocal
# Runtime module contract: modules under app/modules/ wire themselves in by
# discovery. Register each present module's ORM models with Base.metadata now,
# before create_all() runs in the lifespan startup.
from app import modules as module_registry
module_registry.register_models()
from app.routers import auth, labs, admin, curriculum, courses, course_data, competitions, dashboard, setup, curriculum_admin, instructor, quiz, profile, exercise_quiz, webauthn
from app.cyber_dna import router as dna_router
from app.consent import router as consent_router
from app.consent.middleware import consent_enforcement
from app.routers import identity as identity_router
from app.routers import sso as sso_router
from app.routers import analytics as analytics_router
from app.routers import settings as settings_router
from app.routers import modules as modules_router
from app.routers import rangebox as rangebox_router
from app.routers import about as about_router
from app.routers import threat_awareness as threat_awareness_router
from app.routers import ransomware_activity as ransomware_activity_router
from app.routers import public_config as public_config_router
from app.routers import public_usage as public_usage_router
from app.routers import usage as usage_router
from app.routers import nice as nice_router
from app.routers import governance as governance_router
from app.routers import lti as lti_router
from app.routers import accommodations as accommodations_router
from app.routers import reviews as reviews_router
from app.routers import evidence as evidence_router
from app.routers import workbook_answers as workbook_answers_router
from app.routers import journeys as journeys_router
from app.routers import campaigns as campaigns_router
from app.routers import tickets as tickets_router
from app.routers import cleanroom as cleanroom_router
from app.routers import consent_statements as consent_statements_router
from app.routers import issues as issues_router
from app.routers import support as support_router
from app.routers import impact as impact_router
from app.routers import recognition as recognition_router
from app.routers import archive as archive_router
from app.routers import practice as practice_router
from app.routers import capstones as capstones_router
from app.routers import competency_reviews as competency_reviews_router
from app.routers import audit as audit_router
from app.routers import planning as planning_router
from app.routers import open_badges as open_badges_router
from app.services import data_labels as data_labels_service
from app.routers import reports as reports_router
from app.routers import question_bank as question_bank_router
from app.routers import security_admin as security_admin_router
from app.routers import portfolio_shares as portfolio_shares_router
from app.routers import navigation as navigation_router
from app.routers import learning_opportunities as learning_opportunities_router
from app.routers import lab_submissions as lab_submissions_router
from app.services.scheduler import start_scheduler, shutdown_scheduler
from app.services.db_integrity import ensure_ledger
from app.config import settings, validate_settings
from app.version import APP_VERSION, RELEASE_NAME
from app.ratelimit import create_limiter
from app.request_limits import BodySizeLimitMiddleware
from app.actor import set_request_id, clear_actor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Rate limiter - uses IP address for identification
# Default: 100 requests per minute for authenticated endpoints
# Auth endpoints have stricter limits configured in their router
#
# Storage: RATELIMIT_STORAGE_URI picks the counter backend (any URI the
# `limits` library accepts, e.g. redis://host:6379 or memcached://host:11211).
# The default "memory://" keeps counters PER PROCESS, so with N uvicorn
# workers the effective limit is up to N times the configured value. Set a
# shared backend whenever the API runs multi-worker and strict limits matter.
# NOTE: routers build their own Limiter instances via app.ratelimit so their
# limits stay in sync with the same shared storage backend.
limiter = create_limiter(default_limits=["100/minute"])

# Scheduler leader election. Every uvicorn worker runs the lifespan below, so
# without a guard each worker would start its own copy of the background
# scheduler and the cleanup jobs would race (double session teardown, etc.).
# A Postgres session-level advisory lock elects one leader: the same pattern
# must outlive any single transaction. The winning worker holds a dedicated
# connection for its whole life; when that process dies, Postgres releases the
# lock and the next restarted worker can win it.
_SCHEDULER_LEADER_LOCK_KEY = 7391002
_scheduler_leader_conn = None


def _try_acquire_scheduler_leadership() -> bool:
    """Return True when this worker should run the background scheduler.

    Grabs pg_try_advisory_lock on a connection detached from the pool and
    keeps it open for the process lifetime, which is what keeps the
    session-level lock held. Fails open (returns True) when the probe itself
    errors, because no scheduler at all is worse than a duplicated one.
    """
    global _scheduler_leader_conn
    from sqlalchemy import text
    try:
        conn = engine.connect()
    except Exception as e:
        logger.warning(
            "Scheduler leader election: connect failed (%s); "
            "running scheduler in this worker anyway", e)
        return True
    try:
        got = conn.execute(
            text("SELECT pg_try_advisory_lock(:k)"),
            {"k": _SCHEDULER_LEADER_LOCK_KEY},
        ).scalar()
    except Exception as e:
        conn.close()
        logger.warning(
            "Scheduler leader election: lock probe failed (%s); "
            "running scheduler in this worker anyway", e)
        return True
    if got:
        # Close the transaction opened by the lock probe. pg_try_advisory_lock
        # is session-scoped, so the lock survives the commit; leaving the
        # session idle-in-transaction would hold a snapshot for the process
        # lifetime and block autovacuum from reclaiming dead tuples.
        conn.commit()
        # Detach so the pool never recycles this connection (recycling would
        # silently drop the session lock) and pool capacity is not reduced.
        # Keep the Connection object itself: detach() returns None in this
        # SQLAlchemy version, and letting the object be garbage-collected would
        # close the DBAPI session and release the advisory lock.
        conn.detach()
        _scheduler_leader_conn = conn
        return True
    conn.close()
    return False


def _release_scheduler_leadership() -> None:
    """Close the detached leader connection, releasing the advisory lock."""
    global _scheduler_leader_conn
    if _scheduler_leader_conn is not None:
        try:
            _scheduler_leader_conn.close()
        except Exception:
            pass
        _scheduler_leader_conn = None


_SCHEMA_LOCK_KEY = 20261110


def _initialize_schema() -> None:
    """Create missing tables once, even when several workers start together.

    ``Base.metadata.create_all`` uses checkfirst, which is not atomic: two
    workers can both see a missing table and race to create it, producing
    DuplicateTable/UniqueViolation startup failures. A PostgreSQL advisory lock
    serializes schema initialization across workers and replicas.
    """
    with schema_engine.connect() as conn:
        is_postgres = conn.dialect.name == "postgresql"
        if is_postgres:
            # Bound the wait: a stale holder must not freeze startup forever.
            conn.execute(text("SET lock_timeout = '30s'"))
            conn.execute(
                text("SELECT pg_advisory_lock(:key)"),
                {"key": _SCHEMA_LOCK_KEY},
            )
            conn.commit()
        try:
            Base.metadata.create_all(bind=conn)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            if is_postgres:
                try:
                    conn.execute(
                        text("SELECT pg_advisory_unlock(:key)"),
                        {"key": _SCHEMA_LOCK_KEY},
                    )
                    conn.commit()
                except Exception:
                    conn.rollback()


def _stamp_or_upgrade_alembic() -> None:
    """Bring an existing database onto Alembic without racing sibling workers.

    The inline migrations in the lifespan have already made the schema current
    for this release. If the database has no ``alembic_version`` row, stamp it
    at head; otherwise upgrade any newer revisions. The call shares the schema
    advisory lock and passes the locked connection to Alembic so DDL cannot
    race a second worker.
    """
    from alembic import command
    from sqlalchemy import inspect as sa_inspect

    backend_dir = Path(__file__).resolve().parents[1]
    from alembic.config import Config

    cfg = Config(str(backend_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    with schema_engine.connect() as conn:
        is_postgres = conn.dialect.name == "postgresql"
        if is_postgres:
            # A stale holder must not block startup forever; the inline schema
            # is already current, so timing out is safe and logged below.
            conn.execute(text("SET lock_timeout = '30s'"))
            conn.execute(
                text("SELECT pg_advisory_lock(:key)"),
                {"key": _SCHEMA_LOCK_KEY},
            )
            conn.commit()
        try:
            inspector = sa_inspect(conn)
            current = None
            if "alembic_version" in inspector.get_table_names():
                row = conn.execute(
                    text("SELECT version_num FROM alembic_version LIMIT 1")
                ).fetchone()
                current = row[0] if row else None
            conn.commit()
            cfg.attributes["connection"] = conn
            if current is None:
                command.stamp(cfg, "head")
                logger.info("Alembic baseline stamped at head.")
            else:
                command.upgrade(cfg, "head")
                logger.info("Alembic upgraded from %s to head.", current)
        finally:
            cfg.attributes.pop("connection", None)
            if is_postgres:
                try:
                    conn.execute(
                        text("SELECT pg_advisory_unlock(:key)"),
                        {"key": _SCHEMA_LOCK_KEY},
                    )
                    conn.commit()
                except Exception:
                    conn.rollback()


def _production_startup() -> bool:
    """True when this process is a production-intended deployment."""
    environment = (settings.ENVIRONMENT or "").strip().lower()
    mode = (settings.OCR_DEPLOYMENT_MODE or "").strip().lower()
    return environment in {"production", "prod"} or mode in {"production", "prod"}


def _run_startup_step(name: str, step) -> None:
    """Run a security-critical startup step; fail closed in production.

    A tenant-RLS or ledger failure must not leave a production process running
    with weaker isolation. Development keeps the warning so a partially
    configured workstation can still boot.
    """
    try:
        step()
    except Exception as exc:
        if _production_startup():
            logger.error("%s failed; refusing to start: %s", name, exc)
            raise
        logger.warning("%s skipped: %s", name, exc)


def _setup_integrity_ledger() -> None:
    ensure_ledger(schema_engine)


def _apply_tenant_rls() -> None:
    from app.services import tenant_rls

    tenant_rls.apply(schema_engine)


def _apply_db_invariants() -> None:
    from app.services import db_invariants

    db_invariants.apply(schema_engine)


def _seed_rbac_catalog() -> None:
    from app.services import rbac as _rbac

    db = SessionLocal()
    try:
        _rbac.seed(db)
    finally:
        db.close()


def _ensure_security_event_rls() -> None:
    from app.services import security_events as _security_events

    _security_events.ensure_rls(schema_engine)


def _ensure_evidence_guard() -> None:
    from app.services import evidence as _evidence

    with schema_engine.begin() as conn:
        _evidence.ensure_append_only(conn)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting SWOCTS Cyber Range...")

    # Validate security-critical configuration at startup, not at import time.
    # This keeps `import app.config` safe for scripts while still failing fast
    # before the server begins serving requests.
    validate_settings()

    # Wait for database to become available (handles Docker restart race condition
    # where backend starts before PostgreSQL is accepting connections)
    import asyncio as _asyncio

    max_retries = 30
    retry_delay = 2  # seconds
    for attempt in range(1, max_retries + 1):
        try:
            _initialize_schema()
            logger.info("Database schema initialized successfully.")
            break
        except OperationalError as e:
            if attempt == max_retries:
                logger.error(
                    "Could not connect to database after %d attempts (%ds). Giving up.",
                    max_retries, max_retries * retry_delay,
                )
                raise
            logger.warning(
                "Database not ready (attempt %d/%d): %s -- retrying in %ds...",
                attempt, max_retries, str(e).split('\n')[0], retry_delay,
            )
            await _asyncio.sleep(retry_delay)
        except (IntegrityError, ProgrammingError) as e:
            # Multiple uvicorn workers can race on first startup. The advisory
            # lock should prevent this, but retry once if the database reports
            # a concurrent DDL winner.
            if attempt == max_retries:
                logger.error(
                    "Schema initialization failed after %d attempts: %s",
                    max_retries, str(e).split('\n')[0],
                )
                raise
            logger.warning(
                "Concurrent schema initialization (attempt %d/%d): %s -- retrying in %ds...",
                attempt, max_retries, str(e).split('\n')[0], retry_delay,
            )
            await _asyncio.sleep(retry_delay)

    # Add missing columns to existing tables (safe idempotent migration)
    from sqlalchemy import inspect as sa_inspect
    with schema_engine.connect() as conn:
        inspector = sa_inspect(conn)
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]
        if 'is_course_exclusive' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN is_course_exclusive BOOLEAN DEFAULT FALSE"))
            conn.commit()
            logger.info("Added is_course_exclusive column to labs table")

        courses_columns = [c['name'] for c in inspector.get_columns('courses')]
        if 'is_archived' not in courses_columns:
            conn.execute(text("ALTER TABLE courses ADD COLUMN is_archived BOOLEAN DEFAULT FALSE"))
            conn.commit()
            logger.info("Added is_archived column to courses table")

        # Widen wireguard_configs.private_key for Fernet-encrypted keys (~128 chars)
        if 'wireguard_configs' in inspector.get_table_names():
            wg_columns = {c['name']: c for c in inspector.get_columns('wireguard_configs')}
            if 'private_key' in wg_columns:
                col_type = str(wg_columns['private_key']['type'])
                # Check if column is still VARCHAR(100) and needs widening
                if '100' in col_type:
                    conn.execute(text("ALTER TABLE wireguard_configs ALTER COLUMN private_key TYPE VARCHAR(256)"))
                    conn.commit()
                    logger.info("Widened wireguard_configs.private_key to VARCHAR(256)")

        if 'is_course_available' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN is_course_available BOOLEAN DEFAULT FALSE"))
            # Backfill: labs already marked course-exclusive should also be course-available
            conn.execute(text("UPDATE labs SET is_course_available = TRUE WHERE is_course_exclusive = TRUE"))
            conn.commit()
            logger.info("Added is_course_available column to labs table")

        if 'content_version' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN content_version VARCHAR(32)"))
            conn.commit()
            logger.info("Added content_version column to labs table")

        for column in ("prerequisites", "mapped_skills", "assessment_criteria", "mitre_attack"):
            if column not in labs_columns:
                conn.execute(text(f"ALTER TABLE labs ADD COLUMN {column} TEXT"))
                conn.commit()
                logger.info("Added %s column to labs table", column)

        completion_columns = {c['name'] for c in inspector.get_columns('lab_completions')}
        if 'competency_model_version' not in completion_columns:
            conn.execute(text("ALTER TABLE lab_completions ADD COLUMN competency_model_version VARCHAR(32)"))
            conn.commit()
            logger.info("Added competency_model_version column to lab_completions table")
        if 'competency_mapping' not in completion_columns:
            conn.execute(text("ALTER TABLE lab_completions ADD COLUMN competency_mapping TEXT"))
            conn.commit()
            logger.info("Added competency_mapping column to lab_completions table")
        if 'lab_difficulty_snapshot' not in completion_columns:
            conn.execute(text("ALTER TABLE lab_completions ADD COLUMN lab_difficulty_snapshot VARCHAR(20)"))
            conn.commit()
            logger.info("Added lab_difficulty_snapshot column to lab_completions table")

        # --- Role-based access: add 'role' column to users ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'role' not in users_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'student' NOT NULL"))
            conn.execute(text("UPDATE users SET role = 'admin' WHERE is_admin = TRUE"))
            conn.execute(text("UPDATE users SET role = 'student' WHERE is_admin = FALSE"))
            conn.commit()
            logger.info("Added role column to users table, migrated from is_admin")

        # --- Tenant boundary: add 'institution_id' to users ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'institution_id' not in users_columns:
            conn.execute(text(
                "ALTER TABLE users ADD COLUMN institution_id "
                "VARCHAR(64) DEFAULT 'default' NOT NULL"
            ))
            conn.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_users_institution_id "
                "ON users (institution_id)"
            ))
            conn.commit()
            logger.info("Added institution_id column to users table")

        # --- MFA lifecycle and password rehash stamps ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        for column, ddl in (
            ("mfa_failed_attempts", "INTEGER NOT NULL DEFAULT 0"),
            ("mfa_last_failed_at", "TIMESTAMP"),
            ("mfa_locked_until", "TIMESTAMP"),
            ("mfa_recovery_generated_at", "TIMESTAMP"),
            ("password_rehashed_at", "TIMESTAMP"),
            ("security_version", "INTEGER NOT NULL DEFAULT 1"),
        ):
            if column not in users_columns:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {column} {ddl}"))
                conn.commit()
                logger.info("Added %s column to users table", column)

        # --- Profile avatar: add 'avatar_data' to users (base64 data URL) ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'avatar_data' not in users_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN avatar_data TEXT"))
            conn.commit()
            logger.info("Added avatar_data column to users table")

        # --- Avatar border style/colour (profile + celebration wall) ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        avatar_border_columns = {
            'avatar_border_style': "VARCHAR(20) DEFAULT 'solid' NOT NULL",
            'avatar_border_color': "VARCHAR(20) DEFAULT 'blue' NOT NULL",
        }
        for column, ddl in avatar_border_columns.items():
            if column not in users_columns:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {column} {ddl}"))
                conn.commit()
                logger.info("Added %s column to users table", column)

        # --- Celebration wall / scoreboard name preference ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'scoreboard_name_mode' not in users_columns:
            conn.execute(text(
                "ALTER TABLE users ADD COLUMN scoreboard_name_mode "
                "VARCHAR(20) DEFAULT 'real_name' NOT NULL"
            ))
            conn.commit()
            logger.info("Added scoreboard_name_mode column to users table")

        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'certificates_public' not in users_columns:
            conn.execute(text(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS certificates_public "
                "BOOLEAN DEFAULT TRUE NOT NULL"
            ))
            conn.commit()
            logger.info("Added certificates_public column to users table")

        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'is_minor' not in users_columns:
            conn.execute(text(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_minor "
                "BOOLEAN DEFAULT FALSE NOT NULL"
            ))
            conn.commit()
            logger.info("Added is_minor column to users table")

        # --- Optional survey consent (platform/usage surveys only) ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        survey_columns = {
            'survey_opt_in': "BOOLEAN DEFAULT FALSE NOT NULL",
            'survey_opt_in_at': "TIMESTAMP",
            'survey_consent_version': "VARCHAR(32)",
        }
        for column, ddl in survey_columns.items():
            if column not in users_columns:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {column} {ddl}"))
                conn.commit()
                logger.info("Added %s column to users table", column)

        # --- Hidden achievement display preference ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'show_hidden_achievements' not in users_columns:
            conn.execute(text(
                "ALTER TABLE users ADD COLUMN show_hidden_achievements "
                "BOOLEAN DEFAULT FALSE NOT NULL"
            ))
            conn.commit()
            logger.info("Added show_hidden_achievements column to users table")

        # --- Personal-data export timestamp (privacy panel) ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'data_exported_at' not in users_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN data_exported_at TIMESTAMP"))
            conn.commit()
            logger.info("Added data_exported_at column to users table")

        # --- Equipped achievement title (Skill DNA character sheet) ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'equipped_title' not in users_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN equipped_title VARCHAR(64)"))
            conn.commit()
            logger.info("Added equipped_title column to users table")

        # --- Achievement studio metadata (group, tier, difficulty, points) ---
        if 'custom_achievements' in inspector.get_table_names():
            custom_columns = {
                c['name'] for c in sa_inspect(conn).get_columns('custom_achievements')
            }
            custom_ddl = {
                'group_key': "VARCHAR(30) DEFAULT 'custom' NOT NULL",
                'tier': "VARCHAR(20) DEFAULT 'bronze' NOT NULL",
                'difficulty': "VARCHAR(20) DEFAULT 'standard' NOT NULL",
                'points': "INTEGER DEFAULT 10 NOT NULL",
            }
            for column, ddl in custom_ddl.items():
                if column not in custom_columns:
                    conn.execute(text(
                        f"ALTER TABLE custom_achievements ADD COLUMN {column} {ddl}"
                    ))
                    conn.commit()
                    logger.info("Added %s column to custom_achievements table", column)

        # --- Event experience template (Cyber Discovery) ---
        if 'competitions' in inspector.get_table_names():
            competition_columns = {
                c['name'] for c in sa_inspect(conn).get_columns('competitions')
            }
            if 'experience_key' not in competition_columns:
                conn.execute(text(
                    "ALTER TABLE competitions ADD COLUMN experience_key VARCHAR(40)"
                ))
                conn.commit()
                logger.info("Added experience_key column to competitions table")

        # --- SSO-managed account flag (Enterprise 3.1) ---
        users_columns = [c['name'] for c in inspector.get_columns('users')]
        if 'password_login_disabled' not in users_columns:
            conn.execute(text(
                "ALTER TABLE users ADD COLUMN password_login_disabled "
                "BOOLEAN DEFAULT FALSE NOT NULL"
            ))
            conn.commit()
            logger.info("Added password_login_disabled column to users table")

        # --- Lab visibility lifecycle: add 'visibility' and 'created_by' to labs ---
        # Re-read labs columns after potential earlier migrations
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]
        if 'visibility' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN visibility VARCHAR(20) DEFAULT 'public' NOT NULL"))
            conn.execute(text("ALTER TABLE labs ADD COLUMN created_by INTEGER REFERENCES users(id) ON DELETE SET NULL"))
            conn.execute(text("""
                UPDATE labs SET visibility = CASE
                    WHEN is_course_exclusive = TRUE AND is_course_available = TRUE THEN 'course'
                    WHEN is_course_exclusive = TRUE AND is_course_available = FALSE THEN 'draft'
                    ELSE 'public'
                END
            """))
            conn.commit()
            logger.info("Added visibility/created_by columns to labs table, migrated from boolean flags")

        # --- Workbook deep-link: add 'workbook' column to labs ---
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]
        if 'workbook' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN workbook VARCHAR(255)"))
            conn.commit()
            logger.info("Added workbook column to labs table")

        # --- Curriculum chapter display ID: add 'chapter_id' to labs ---
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]
        if 'chapter_id' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN chapter_id VARCHAR(32)"))
            conn.commit()
            logger.info("Added chapter_id column to labs table")

        # --- Framework alignment: competency, refs, measurable outcome ---
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]
        for column, ddl in (
            ("primary_competency", "VARCHAR(64)"),
            ("framework_refs", "TEXT"),
            ("measurable_outcome", "TEXT"),
        ):
            if column not in labs_columns:
                conn.execute(text(f"ALTER TABLE labs ADD COLUMN {column} {ddl}"))
                conn.commit()
                logger.info("Added %s column to labs table", column)

        # --- Week number: add 'week' column to labs for auto-assignment grouping ---
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]
        if 'week' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN week INTEGER"))
            conn.commit()
            logger.info("Added week column to labs table")

        # --- Shared-VM dependency: add 'requires_kvm' column to labs ---
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]
        if 'requires_kvm' not in labs_columns:
            conn.execute(text("ALTER TABLE labs ADD COLUMN requires_kvm BOOLEAN DEFAULT FALSE"))
            conn.commit()
            logger.info("Added requires_kvm column to labs table")

        # --- Bonus labs: add 'counts_toward_certificate' to labs ---
        if 'counts_toward_certificate' not in labs_columns:
            conn.execute(text(
                "ALTER TABLE labs ADD COLUMN counts_toward_certificate "
                "BOOLEAN DEFAULT TRUE NOT NULL"
            ))
            conn.commit()
            logger.info("Added counts_toward_certificate column to labs table")
        labs_columns = [c['name'] for c in inspector.get_columns('labs')]

        # --- Track sequential gating: add 'sequential' column to tracks ---
        tracks_columns = [c['name'] for c in inspector.get_columns('tracks')]
        if 'sequential' not in tracks_columns:
            conn.execute(text("ALTER TABLE tracks ADD COLUMN sequential BOOLEAN DEFAULT TRUE NOT NULL"))
            conn.commit()
            logger.info("Added sequential column to tracks table")

        # --- RangeBox: add 'rangebox_enabled' column to lab_sessions ---
        lab_sessions_columns = [c['name'] for c in inspector.get_columns('lab_sessions')]
        if 'rangebox_enabled' not in lab_sessions_columns:
            conn.execute(text("ALTER TABLE lab_sessions ADD COLUMN rangebox_enabled BOOLEAN DEFAULT FALSE"))
            conn.commit()
            logger.info("Added rangebox_enabled column to lab_sessions table")

        # --- Users: optional account email consent (PIPEDA withdrawal record)
        if 'users' in inspector.get_table_names():
            user_columns = {c['name'] for c in inspector.get_columns('users')}
            if 'email_notifications' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN email_notifications BOOLEAN DEFAULT TRUE NOT NULL"
                ))
                conn.commit()
                logger.info("Added email_notifications column to users table")
            if 'email_consent_version' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN email_consent_version VARCHAR(32)"
                ))
                conn.commit()
                logger.info("Added email_consent_version column to users table")
            if 'email_consent_updated_at' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN email_consent_updated_at TIMESTAMP"
                ))
                conn.commit()
                logger.info("Added email_consent_updated_at column to users table")
            if 'login_streak' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN login_streak INTEGER DEFAULT 0 NOT NULL"
                ))
                conn.commit()
                logger.info("Added login_streak column to users table")
            if 'last_login_day' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN last_login_day DATE"
                ))
                conn.commit()
                logger.info("Added last_login_day column to users table")
            if 'age_band' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN age_band VARCHAR(16)"
                ))
                conn.commit()
                logger.info("Added age_band column to users table")
            if 'parental_consent_reference' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN parental_consent_reference VARCHAR(255)"
                ))
                conn.commit()
                logger.info("Added parental_consent_reference column to users table")
            if 'parental_consent_recorded_at' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN parental_consent_recorded_at TIMESTAMP"
                ))
                conn.commit()
                logger.info("Added parental_consent_recorded_at column to users table")
            if 'privacy_acknowledged_at' not in user_columns:
                conn.execute(text(
                    "ALTER TABLE users ADD COLUMN privacy_acknowledged_at TIMESTAMP"
                ))
                conn.commit()
                logger.info("Added privacy_acknowledged_at column to users table")
            # Safety net for accounts already marked as minors: public
            # scoreboards and public certificate verification stay off.
            conn.execute(text(
                "UPDATE users SET show_on_scoreboard = false, "
                "scoreboard_name_mode = 'anonymous', certificates_public = false "
                "WHERE is_minor = true"
            ))
            conn.commit()
            if conn.dialect.name == "postgresql":
                # Private-by-default also applies to raw inserts and scripts
                # that omit the columns.
                conn.execute(text(
                    "ALTER TABLE users ALTER COLUMN show_on_scoreboard SET DEFAULT false"
                ))
                conn.execute(text(
                    "ALTER TABLE users ALTER COLUMN scoreboard_name_mode SET DEFAULT 'anonymous'"
                ))
                conn.execute(text(
                    "ALTER TABLE users ALTER COLUMN certificates_public SET DEFAULT false"
                ))
                conn.execute(text(
                    "ALTER TABLE users ALTER COLUMN email_notifications SET DEFAULT false"
                ))
                conn.commit()

        # --- Competitions: archive flag (keeps results, hides from default list)
        if 'competitions' in inspector.get_table_names():
            comp_columns = {c['name'] for c in inspector.get_columns('competitions')}
            if 'is_archived' not in comp_columns:
                conn.execute(text(
                    "ALTER TABLE competitions ADD COLUMN is_archived BOOLEAN DEFAULT FALSE NOT NULL"
                ))
                conn.commit()
                logger.info("Added is_archived column to competitions table")
            if 'logo_data' not in comp_columns:
                conn.execute(text(
                    "ALTER TABLE competitions ADD COLUMN logo_data TEXT"
                ))
                conn.commit()
                logger.info("Added logo_data column to competitions table")

        # --- Competition sponsors: logo payload (newer than the sponsor table)
        if 'competition_sponsors' in inspector.get_table_names():
            sponsor_columns = {
                c['name'] for c in inspector.get_columns('competition_sponsors')
            }
            if 'logo_data' not in sponsor_columns:
                conn.execute(text(
                    "ALTER TABLE competition_sponsors ADD COLUMN logo_data TEXT"
                ))
                conn.commit()
                logger.info("Added logo_data column to competition_sponsors table")
            sponsor_columns = {
                c['name'] for c in inspector.get_columns('competition_sponsors')
            }
            if 'website_url' not in sponsor_columns:
                conn.execute(text(
                    "ALTER TABLE competition_sponsors ADD COLUMN website_url VARCHAR(500)"
                ))
                conn.commit()
                logger.info("Added website_url column to competition_sponsors table")

        # --- Pulse surveys: optional trending-topic interest
        if 'exercise_pulse_surveys' in inspector.get_table_names():
            pulse_columns = {
                c['name'] for c in inspector.get_columns('exercise_pulse_surveys')
            }
            if 'topic_interest' not in pulse_columns:
                conn.execute(text(
                    "ALTER TABLE exercise_pulse_surveys ADD COLUMN topic_interest VARCHAR(50)"
                ))
                conn.commit()
                logger.info("Added topic_interest column to exercise_pulse_surveys table")

        # --- Achievements: allow awards outside a course (standalone labs,
        # competitions). Hidden/global badges were unreachable for students
        # with no enrollment while the column was NOT NULL.
        if 'achievements' in inspector.get_table_names():
            ach_columns = {c['name']: c for c in inspector.get_columns('achievements')}
            course_col = ach_columns.get('course_id')
            if course_col is not None and not course_col.get('nullable', True):
                conn.execute(text(
                    "ALTER TABLE achievements ALTER COLUMN course_id DROP NOT NULL"
                ))
                conn.commit()
                logger.info("Allowed global achievements (course_id nullable)")

        # --- Assignment start_date: add 'start_date' column to assignments ---
        if 'assignments' in inspector.get_table_names():
            asn_columns = [c['name'] for c in inspector.get_columns('assignments')]
            if 'start_date' not in asn_columns:
                conn.execute(text("ALTER TABLE assignments ADD COLUMN start_date TIMESTAMP"))
                conn.commit()
                logger.info("Added start_date column to assignments table")

        # --- Course lab display_name: add 'display_name' column to course_lab_assignments ---
        if 'course_lab_assignments' in inspector.get_table_names():
            cla_columns = [c['name'] for c in inspector.get_columns('course_lab_assignments')]
            if 'display_name' not in cla_columns:
                conn.execute(text("ALTER TABLE course_lab_assignments ADD COLUMN display_name VARCHAR(255)"))
                conn.commit()
                logger.info("Added display_name column to course_lab_assignments table")

        # --- Competitions: participant source (new sign-up vs existing opt-in) ---
        if 'competition_participants' in inspector.get_table_names():
            cp_columns = {c['name'] for c in inspector.get_columns('competition_participants')}
            if 'source' not in cp_columns:
                conn.execute(text(
                    "ALTER TABLE competition_participants "
                    "ADD COLUMN source VARCHAR(20) DEFAULT 'opt_in' NOT NULL"
                ))
                conn.commit()
                logger.info("Added source column to competition_participants")

        # --- SOC Deliverables Workspace: new columns ---


        # --- Shared VM lifecycle tables ---

    # Backfill competency mapping snapshots for completions created before the
    # versioned model existed. The suffix makes the backfill explicit.
    try:
        from app.database import SessionLocal as _BackfillSession
        from app.services.competency_model import backfill_completion_mappings

        _backfill_db = _BackfillSession()
        try:
            _backfilled = backfill_completion_mappings(_backfill_db)
            if _backfilled:
                logger.info(
                    "Backfilled competency mappings for %d lab completions",
                    _backfilled,
                )
        finally:
            _backfill_db.close()
    except Exception as _exc:
        logger.warning("Competency mapping backfill skipped: %s", _exc)

    # Seed default platform settings
    from app.services.settings_service import seed_defaults
    from app.database import SessionLocal
    settings_db = SessionLocal()
    try:
        seed_defaults(settings_db)
        # A row created before encrypted TOTP secrets must not stay plaintext
        # forever. Re-encrypt in place; the read path keeps its safety net.
        try:
            from app.services import mfa as _mfa

            _mfa.reencrypt_legacy_secrets(settings_db)
        except Exception as _exc:
            logger.warning("Legacy TOTP secret re-encryption skipped: %s", _exc)
    finally:
        settings_db.close()

    # Seed NICE Framework reference data from the bundled snapshot on first
    # boot so the authoring dropdown works without outbound network access.
    try:
        from app.services.nice_framework import seed_if_empty as _seed_nice

        _nice_db = SessionLocal()
        try:
            _seed_nice(_nice_db)
            from app.services.nice_framework import seed_lab_mappings as _seed_nice_labs
            _seed_nice_labs(_nice_db)
        finally:
            _nice_db.close()
    except Exception as _exc:
        logger.warning("NICE Framework seed skipped: %s", _exc)

    # Enable each optional module this tier's entitlement grants, so the runtime
    # gate (module_access_control middleware) unlocks without a manual toggle.
    # entitlement.modules is written by the release pipeline from the tier's
    # module list (e.g. ["soc"] on a SOC tier); base tiers have none.
    from app import entitlement as _ent
    from app.services import settings_service as _mod_ss
    mod_db = SessionLocal()
    try:
        # Seed the entitlement's modules as the first-run DEFAULT only. Entitlement
        # decides what a tier MAY enable; once the operator has completed setup,
        # their choice (setup wizard or Admin Settings > Modules) is authoritative
        # and must not be re-forced on every boot -- otherwise disabling a module
        # never sticks. Before setup, seed the default so the module works
        # out of the box on the entitled tier.
        _setup_done = (_mod_ss.get_setting(mod_db, "setup_complete", "false") or "").lower() in ("true", "1", "yes")
        if not _setup_done:
            for _m in _ent.modules():
                _key = f"module_{_m}_enabled"
                if (_mod_ss.get_setting(mod_db, _key, "false") or "").lower() not in ("true", "1", "yes"):
                    _mod_ss.set_setting(mod_db, _key, "true")
                    logger.info("Enabled module '%s' from entitlement (first-run default)", _m)
    except Exception as e:
        logger.warning(f"Module enable seeding: {e}")
    finally:
        mod_db.close()

    # (SOC team-game scenario auto-discover and stuck-exercise recovery removed
    # with the team-game module.)

    # Auto-apply firewall rules on startup so the server is secure after reboot
    # (same rules the admin "Fix Rules" button applies, but automatic)
    _dm = None
    try:
        import requests as req_lib
        from app.config import settings
        from app.services.docker_manager import DockerManager
        _dm = DockerManager()

        applied = []
        # 1. Peer Manager VPN rules
        try:
            api_url = settings.WG_API_URL
            headers = {}
            if settings.WG_API_KEY:
                headers["X-API-Key"] = settings.WG_API_KEY
            resp = req_lib.post(f"{api_url}/firewall/ensure", headers=headers, timeout=10)
            if resp.status_code == 200:
                applied.extend(resp.json().get("rules", []))
        except Exception as fw_e:
            logger.warning(f"Startup firewall -- Peer Manager: {fw_e}")

        # 2. Lab network isolation (outbound: lab→host LAN)
        applied.extend(_dm.ensure_lab_network_isolation())

        # 2b. Default-deny lab egress: platform, host, internet, metadata.
        applied.extend(_dm.ensure_lab_egress_isolation())

        # 3. Inbound isolation (external interfaces → Docker lab networks)
        applied.extend(_dm.ensure_inbound_isolation())

        # 4. Reattach live RangeBox proxy networks after a backend restart.
        try:
            reattached = _dm.ensure_proxy_attachments()
            if reattached:
                logger.info("Startup proxy reattach: %s", ", ".join(reattached))
        except Exception as proxy_e:
            logger.warning(f"Startup proxy reattach: {proxy_e}")

        if applied:
            logger.info("Startup firewall: applied %d rules", len(applied))
        else:
            logger.info("Startup firewall: all rules already in place")
    except Exception as e:
        logger.warning(f"Startup firewall auto-apply: {e}")
    finally:
        # This client is only needed for the one-shot rule pass. Closing it
        # releases its socket/connection pool instead of keeping it for the
        # whole process lifetime.
        if _dm is not None:
            _dm.close()

    # Bring an existing database onto Alembic after the inline migrations have
    # made the schema current. This runs under the schema advisory lock and
    # passes the locked connection to Alembic. A failure is logged but does not
    # take down a running platform whose inline schema is already current.
    try:
        _stamp_or_upgrade_alembic()
    except Exception as exc:
        logger.warning("Alembic stamp/upgrade skipped: %s", exc)

    # Enforce the runtime identity boundary. A superuser or BYPASSRLS role
    # silently defeats tenant RLS even when FORCE ROW LEVEL SECURITY is set.
    # Production refuses to serve; development warns so a single-role sandbox
    # still works.
    try:
        with engine.connect() as conn:
            identity = conn.execute(
                text(
                    "SELECT rolsuper, rolbypassrls FROM pg_roles "
                    "WHERE rolname = current_user"
                )
            ).fetchone()
    except Exception as exc:
        logger.warning("Runtime database identity check skipped: %s", exc)
    else:
        if identity and (identity[0] or identity[1]):
            detail = "superuser" if identity[0] else "BYPASSRLS"
            message = (
                f"The application database role is a {detail}; PostgreSQL RLS "
                "is bypassed. Use a non-superuser runtime role."
            )
            if (settings.ENVIRONMENT or "").lower() in {"production", "prod"}:
                raise RuntimeError(message)
            logger.warning(message)

    # Append-only change ledger for critical tables. The triggers attribute
    # application writes to the authenticated actor and flag manual writes as
    # unattributed.
    _run_startup_step("Integrity ledger", _setup_integrity_ledger)

    # Tenant columns, derivation triggers, and forced RLS on the learner-data
    # tables. This is idempotent and backfills legacy rows from their owner.
    _run_startup_step("Tenant RLS", _apply_tenant_rls)
    _run_startup_step("Database invariants", _apply_db_invariants)

    # Seed the reviewed RBAC catalog and install the append-only security event
    # RLS policies. Both are idempotent; an admin's role edits survive a reboot.
    _run_startup_step("RBAC catalog seed", _seed_rbac_catalog)
    _run_startup_step("Security event RLS", _ensure_security_event_rls)

    # Evidence content is append-only; review outcomes move only the workflow
    # fields. The guard is idempotent and re-applied on every start.
    _run_startup_step("Evidence append-only guard", _ensure_evidence_guard)

    # Enterprise deployments can fail fast when a protected route has no
    # authentication dependency. The default is a loud warning so a legacy
    # public endpoint does not take a running platform down during upgrade.
    try:
        from app.security.route_audit import audit_routes, strict_startup_enabled

        _audit = audit_routes(app)
        if _audit["missing"]:
            logger.warning(
                "Route authorization audit: %d protected route(s) have no "
                "recognized auth dependency: %s",
                len(_audit["missing"]),
                ", ".join(item["path"] for item in _audit["missing"][:10]),
            )
        if strict_startup_enabled():
            from app.security.route_audit import raise_for_missing

            raise_for_missing(_audit)
    except RuntimeError:
        raise
    except Exception as exc:
        logger.warning("Route authorization audit skipped: %s", exc)

    # Only the advisory-lock leader runs the scheduler; the other workers
    # serve requests but skip the background cleanup loops.
    scheduler_started = _try_acquire_scheduler_leadership()
    if scheduler_started:
        logger.info("Scheduler leader lock acquired (pid %d); starting background scheduler", os.getpid())
        start_scheduler()
    else:
        logger.info("Scheduler leader lock held by another worker (pid %d); skipping scheduler", os.getpid())
    yield
    # Shutdown
    logger.info("Shutting down...")
    if scheduler_started:
        await shutdown_scheduler()
    _release_scheduler_leadership()


app = FastAPI(
    title="SWOCTS Cyber Range",
    description="Cybersecurity training platform, powered by OpenCyberRange.",
    version=APP_VERSION,
    lifespan=lifespan,
)

async def _database_saturated_handler(request: Request, exc: Exception) -> JSONResponse:
    """Answer a saturated connection pool with a retryable 503.

    SQLAlchemy raises TimeoutError when no pooled connection became free inside
    pool_timeout. Without this handler that surfaces as a 500, which the SPA and
    any monitoring read as a bug rather than as load. Retry-After tells a client
    (and a proxy) how long to wait before trying again.
    """
    from app.services import security_metrics

    security_metrics.record_pool_saturation()
    logger.warning("Database pool saturated on %s; returning 503", request.url.path)
    return JSONResponse(
        status_code=503,
        content={"detail": "The platform is busy. Please try again in a moment."},
        headers={"Retry-After": "5"},
    )

# Attach rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_exception_handler(SQLAlchemyTimeoutError, _database_saturated_handler)

# CORS middleware - configurable via CORS_ORIGINS environment variable
# In production, set CORS_ORIGINS to your domain(s)
cors_origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=[
        "X-Error-Code",
        "X-Reauth-Required",
        "X-Reauth-Purpose",
        "X-Session-Invalid",
        "X-Security-Version",
        "X-Impersonating",
    ],
)

# Central consent gate for derived-data APIs. Individual routers still check
# consent as defense in depth, but every request to a mapped path passes here
# before its service is called.
app.middleware("http")(consent_enforcement)

# Default off: enable_api_docs has no DB row on a fresh install and
# get_setting falls back to "false", so an internet-facing deploy hides the
# API docs until an admin flips the setting (or ENABLE_API_DOCS=true is set).
_DOCS_PATHS = {"/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"}


@app.middleware("http")
async def actor_request_context(request: Request, call_next):
    """Attach a request id and clear the actor context after the response.

    The authenticated actor is set by ``get_current_user``. A system job keeps
    no actor; the database trigger falls back to ``application_name``.
    """
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
    set_request_id(request_id)
    from app.security.tenant import begin_request

    begin_request()
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        clear_actor()
        from app.security.tenant import clear_tenant, end_request

        clear_tenant()
        end_request()
        from app.services.security_events import clear_tenant_context

        clear_tenant_context()


def _wiki_frame_ancestor(db) -> str:
    """Return the origin(s) allowed to frame a cross-origin wiki.

    The admin setting wins. When it is empty, use the configured public app
    origin so a normal single-host deployment needs no extra configuration.
    """
    from app.services import settings_service

    # Same-origin wikis are already covered by 'self'. The TLS split is the
    # one exception: nginx announces the :8443 workbook origin with a request
    # header, and the middleware below derives the SPA origin from the request
    # when the admin has not set the frame ancestor explicitly.
    wiki_origin = (
        settings_service.get_setting_fresh(db, "wiki_origin", "") or ""
    ).strip()
    if not wiki_origin:
        return ""

    configured = (
        settings_service.get_setting_fresh(db, "wiki_frame_ancestor", "") or ""
    ).strip()
    if configured:
        return configured
    for name in ("FRONTEND_BASE_URL", "PUBLIC_BASE_URL"):
        value = (getattr(settings, name, "") or "").strip()
        if value:
            return value.rstrip("/")
    host = (settings.SERVER_PUBLIC_HOST or "").strip()
    if host and host not in ("localhost", "127.0.0.1"):
        return host.rstrip("/") if host.startswith(("http://", "https://")) else f"https://{host}"
    return ""


_FRAME_ANCESTOR_TTL = 30.0
_frame_ancestor_cache: tuple[float, str] = (0.0, "")

# Endpoints used as nginx auth_request subrequests for a wiki location. Every
# one of them can carry the frame-ancestor header so enrolled/admin wikis are
# framed on the same terms as the open range tracks.
_WIKI_AUTH_PATHS = (
    "/api/auth/me",
    "/api/auth/wiki-access",
    "/api/auth/wiki-admin-access",
)


@app.middleware("http")
async def wiki_frame_ancestor_header(request: Request, call_next):
    """Expose the allowed frame ancestor to nginx's auth_request.

    The wiki CSP cannot read PostgreSQL. The internal auth subrequest returns
    this header, nginx captures it with auth_request_set, and the wiki location
    interpolates it into frame-ancestors. The value changes only when the admin
    edits a setting, so it is cached briefly instead of opening a session on
    every auth subrequest.
    """
    global _frame_ancestor_cache

    response = await call_next(request)
    if request.url.path in _WIKI_AUTH_PATHS:
        # nginx marks its auth subrequests with X-Original-URI. Counting them
        # tells an administrator whether the wiki auth cache is absorbing the
        # per-asset fan-out: a MISS or an expiry is one of these.
        if request.headers.get("x-original-uri"):
            from app.services import security_metrics

            security_metrics.record_wiki_auth_subrequest()
        now = time.monotonic()
        expires, value = _frame_ancestor_cache
        if now >= expires:
            db = SessionLocal()
            try:
                value = _wiki_frame_ancestor(db)
            except Exception:
                value = ""
            finally:
                db.close()
            _frame_ancestor_cache = (now + _FRAME_ANCESTOR_TTL, value)
        # The wiki is same-origin by default, so the SPA origin that frames it is
        # the request origin. An explicit wiki_origin setting wins; the platform
        # never derives an uncertified split origin on its own.
        if value:
            response.headers["X-Wiki-Frame-Ancestor"] = value
    return response


@app.middleware("http")
async def docs_access_control(request: Request, call_next):
    """Gate /docs, /redoc, /openapi.json behind the enable_api_docs setting."""
    if request.url.path in _DOCS_PATHS:
        # Env var override for emergency debugging without a running DB
        if os.environ.get("ENABLE_API_DOCS", "").lower() in ("1", "true", "yes"):
            return await call_next(request)
        # Otherwise check the DB setting (cached in memory after first load)
        from app.database import SessionLocal
        from app.services import settings_service
        db = SessionLocal()
        try:
            enabled = settings_service.get_setting_fresh(db, "enable_api_docs", "false")
        finally:
            db.close()
        if enabled.lower() not in ("true", "1", "yes"):
            return JSONResponse(status_code=404, content={"detail": "Not Found"})
    return await call_next(request)


# {prefix: setting_key} built from the discovered modules' manifests. A new
# module declaring gate_prefixes is enforced here with no edit to this file.
_MODULE_GATE = module_registry.gate_map()


@app.middleware("http")
async def export_label_headers(request: Request, call_next):
    """Attach the configured data label to downloadable exports.

    Detection is intentionally response-based so every current and future
    PDF/CSV/attachment endpoint inherits the label without each router having
    to remember. PDF document properties are set by the report builders; this
    adds the machine-readable response headers.
    """
    response = await call_next(request)
    content_type = (response.headers.get("content-type") or "").lower()
    disposition = (response.headers.get("content-disposition") or "").lower()
    # JSON exports do not use an attachment disposition. The route set is small
    # and explicit so a normal JSON API response is never treated as an export.
    json_export_paths = (
        "/api/auth/export",
        "/api/identity/providers/export",
        "/api/profile/career-dossier",
        "/api/profile/portfolio",
        "/api/profile/snapshots",
    )
    json_export = (
        response.headers.get("x-ocr-export") is not None
        or any(
            request.url.path == prefix or request.url.path.startswith(prefix + "/")
            for prefix in json_export_paths
        )
    )
    is_export = (
        "attachment" in disposition
        or content_type.startswith("application/pdf")
        or content_type.startswith("text/csv")
        or json_export
    )
    if not is_export:
        return response
    if json_export:
        response.headers.setdefault("X-OCR-Export", "json")

    from app.database import SessionLocal

    db = SessionLocal()
    try:
        user = getattr(request.state, "user", None)
        if user is None:
            user = data_labels_service.resolve_request_user(request, db)
        if user is not None and (getattr(user, "role", "") or "") != "service_account":
            from app.services import reauth as reauth_service

            if reauth_service.response_requires_reauth(db, user, "export"):
                return JSONResponse(
                    status_code=403,
                    content={
                        "error": "ReauthRequired",
                        "detail": "Re-authentication is required before an export.",
                    },
                    headers={
                        "X-Reauth-Required": "true",
                        "X-Reauth-Purpose": "export",
                    },
                )
        decision = data_labels_service.evaluate_export(
            db, user, request.url.path
        )
        from app.services import security_events

        if not decision.allowed:
            logger.warning(
                "Data-label policy denied export path=%s user_id=%s label=%s reason=%s",
                request.url.path,
                getattr(user, "id", None),
                decision.classification_key,
                decision.reason,
            )
            security_events.record(
                "export.denied",
                outcome="denied",
                actor=user,
                target_type="export",
                target_label=request.url.path,
                path=request.url.path,
                method=request.method,
                status_code=403,
                detail={
                    "classification": decision.classification,
                    "classification_key": decision.classification_key,
                    "reason": decision.reason,
                },
            )
            security_events.mark_request_recorded()
            return JSONResponse(
                status_code=403,
                content={
                    "error": "DataLabelExportDenied",
                    "detail": (
                        "This export is blocked by the institution's "
                        "data-label policy."
                    ),
                    "classification": decision.classification,
                    "classification_key": decision.classification_key,
                },
                headers={
                    "X-Data-Policy": "denied",
                    "X-Data-Classification": decision.classification,
                    "X-Data-Classification-Key": decision.classification_key,
                },
            )
        for key, value in data_labels_service.response_headers(
            decision, request.url.path
        ).items():
            response.headers.setdefault(key, value)
        security_events.record(
            "export.allowed",
            actor=user,
            target_type="export",
            target_label=request.url.path,
            path=request.url.path,
            method=request.method,
            status_code=response.status_code,
            detail={
                "classification": decision.classification,
                "classification_key": decision.classification_key,
                "enforced": decision.enforced,
                "source": decision.source if hasattr(decision, "source") else "role",
            },
        )
        security_events.mark_request_recorded()
    finally:
        db.close()
    return response


@app.middleware("http")
async def security_event_coverage(request: Request, call_next):
    """Record sensitive requests that do not have a richer explicit event.

    Explicit call sites (login, consent, break-glass, export policy) set a
    context marker so this fallback does not duplicate them.
    """
    response = await call_next(request)
    try:
        from app.services import security_events

        security_events.record_http(request, response.status_code)
    except Exception:
        logger.exception("Security event coverage middleware failed")
    return response


@app.middleware("http")
async def public_badge_cors(request: Request, call_next):
    """Allow browser-based third-party Open Badges viewers to fetch credentials.

    Only the public issuer, achievement, subject, and credential endpoints are
    opened. Authenticated badge management stays behind the normal CORS policy.
    """
    response = await call_next(request)
    path = request.url.path
    if path.startswith(
        (
            "/api/badges/issuer",
            "/api/badges/credentials/",
            "/api/badges/achievements/",
            "/api/badges/subjects/",
        )
    ):
        response.headers.setdefault("Access-Control-Allow-Origin", "*")
        response.headers.setdefault("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
    return response


_MODULE_GATE_TTL = 10.0
_module_gate_cache: dict[str, tuple[float, bool]] = {}


@app.middleware("http")
async def module_access_control(request: Request, call_next):
    """Return 404 for disabled module API paths (hot-toggle without restart)."""
    path = request.url.path
    for prefix, setting_key in _MODULE_GATE.items():
        if path.startswith(prefix):
            now = time.monotonic()
            expires, enabled = _module_gate_cache.get(setting_key, (0.0, False))
            if now >= expires:
                from app.services import settings_service

                db = SessionLocal()
                try:
                    enabled = (
                        settings_service.get_setting_fresh(db, setting_key, "false")
                        .lower()
                        in ("true", "1", "yes")
                    )
                finally:
                    db.close()
                _module_gate_cache[setting_key] = (now + _MODULE_GATE_TTL, enabled)
            if not enabled:
                return JSONResponse(
                    status_code=404,
                    content={"detail": "Module is not enabled"},
                )
            break
    return await call_next(request)


# ─── Impersonation read-only middleware ───────────────────────────
# Blocks all mutating requests (POST/PUT/DELETE/PATCH) when the JWT
# carries imp=True, with a small whitelist for safe operations.
_IMPERSONATION_ALLOWED_PATHS = {
    "/api/auth/impersonate/exit",  # Must be able to exit
    "/api/auth/change-password",   # Blocked by own logic, but whitelist avoids double-error
}

@app.middleware("http")
async def impersonation_read_only_middleware(request: Request, call_next):
    if request.method in ("POST", "PUT", "DELETE", "PATCH"):
        path = request.url.path
        if path not in _IMPERSONATION_ALLOWED_PATHS:
            auth_header = request.headers.get("authorization", "")
            if auth_header.startswith("Bearer "):
                token_str = auth_header[7:]
                try:
                    from app.auth import _decode_token

                    payload = _decode_token(
                        token_str,
                        expected_types=("access", "impersonation"),
                        check_revocation=False,
                    )
                    # get_current_user reuses this payload and performs the
                    # revocation check with the request-scoped session.
                    request.state.auth_payload = payload
                    request.state.auth_revocation_checked = False
                    if payload.get("imp"):
                        return JSONResponse(
                            status_code=403,
                            content={
                                "detail": "Action blocked: you are viewing as another user",
                                "impersonating": True,
                            },
                            headers={"X-Impersonating": "true"},
                        )
                except Exception:
                    pass  # Let downstream auth handle invalid tokens
    return await call_next(request)


# Reject oversized request bodies before routing. Upload routes get a larger
# per-path allowance; everything else stays at the default JSON/form cap.
app.add_middleware(BodySizeLimitMiddleware)


# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(webauthn.router)
app.include_router(labs.router, prefix="/api/labs", tags=["Labs"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(
    security_admin_router.router,
    prefix="/api/admin/security",
    tags=["Security administration"],
)
app.include_router(portfolio_shares_router.router, tags=["Portfolio shares"])
app.include_router(navigation_router.router, prefix="/api/navigation", tags=["Navigation"])
app.include_router(
    lab_submissions_router.router,
    prefix="/api",
    tags=["Lab submissions"],
)
app.include_router(
    lab_submissions_router.admin_router,
    prefix="/api/admin",
    tags=["Lab submissions"],
)
app.include_router(curriculum.router, prefix="/api/exercises", tags=["Exercises"])
app.include_router(quiz.router, prefix="/api/exercises", tags=["Quizzes"])
app.include_router(exercise_quiz.router, prefix="/api/exercises", tags=["Exercise Quizzes"])
app.include_router(courses.router, prefix="/api/courses", tags=["Courses"])
app.include_router(course_data.router, prefix="/api/courses", tags=["Course data"])
app.include_router(analytics_router.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(competitions.router, prefix="/api/competitions", tags=["Competitions"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(profile.router, prefix="/api/profile", tags=["Profile"])
app.include_router(learning_opportunities_router.router, prefix="/api/profile", tags=["Profile"])
app.include_router(dna_router.router, prefix="/api/dna", tags=["Cyber DNA"])
app.include_router(consent_router.router, prefix="/api/consent", tags=["Consent"])
app.include_router(identity_router.router, prefix="/api/identity", tags=["Identity Providers"])
app.include_router(sso_router.router, prefix="/api/auth/sso", tags=["Single Sign-On"])
app.include_router(lti_router.router, prefix="/api/lti", tags=["LTI 1.3"])
app.include_router(accommodations_router.router, prefix="/api", tags=["Accommodations"])
app.include_router(reviews_router.router, prefix="/api", tags=["Human review"])
app.include_router(evidence_router.router, prefix="/api/evidence", tags=["Evidence"])
app.include_router(
    evidence_router.competency_router,
    prefix="/api/competencies",
    tags=["Competencies"],
)
app.include_router(
    workbook_answers_router.router,
    prefix="/api/workbook-answers",
    tags=["Workbook answers"],
)
app.include_router(
    journeys_router.router,
    prefix="/api/journeys",
    tags=["Journeys"],
)
app.include_router(
    campaigns_router.router,
    prefix="/api/campaigns",
    tags=["Campaigns"],
)
app.include_router(
    tickets_router.router,
    prefix="/api/campaigns",
    tags=["Campaign tickets"],
)
app.include_router(
    cleanroom_router.router,
    prefix="/api/research",
    tags=["Research clean room"],
)
app.include_router(
    consent_statements_router.router,
    prefix="/api/consent",
    tags=["Consent statements"],
)
app.include_router(
    issues_router.router,
    prefix="/api/issues",
    tags=["Lab issues"],
)
app.include_router(
    support_router.learner,
    prefix="/api/support",
    tags=["Support"],
)
app.include_router(
    support_router.admin,
    prefix="/api/admin/support",
    tags=["Support admin"],
)
app.include_router(
    impact_router.router,
    prefix="/api/impact",
    tags=["Impact"],
)
app.include_router(
    recognition_router.router,
    prefix="/api/recognition",
    tags=["Recognition"],
)
app.include_router(
    archive_router.router,
    prefix="/api/archive",
    tags=["Archive"],
)
app.include_router(
    practice_router.router,
    prefix="/api/practice",
    tags=["Practice"],
)
app.include_router(
    capstones_router.router,
    prefix="/api/capstones",
    tags=["Capstones"],
)
app.include_router(
    competency_reviews_router.router,
    prefix="/api/competency-reviews",
    tags=["Competency reviews"],
)
app.include_router(audit_router.router, prefix="/api", tags=["Audit"])
app.include_router(planning_router.router, prefix="/api", tags=["Course planning"])
app.include_router(open_badges_router.router, prefix="/api", tags=["Open Badges"])
app.include_router(settings_router.router, prefix="/api/settings", tags=["Settings"])
app.include_router(setup.router, prefix="/api/setup", tags=["Setup"])
app.include_router(curriculum_admin.router, prefix="/api/admin/curriculum", tags=["Curriculum Admin"])
app.include_router(instructor.router, prefix="/api/instructor", tags=["Instructor"])
app.include_router(modules_router.router, prefix="/api/modules", tags=["Modules"])
app.include_router(rangebox_router.router, prefix="/api/rangebox", tags=["RangeBox"])
app.include_router(about_router.router, prefix="/api/about", tags=["About"])
app.include_router(
    threat_awareness_router.router,
    prefix="/api/threat-awareness",
    tags=["Threat awareness"],
)
app.include_router(
    ransomware_activity_router.router,
    prefix="/api/ransomware-activity",
    tags=["Threat awareness"],
)
app.include_router(public_config_router.router, prefix="/api", tags=["Public config"])
app.include_router(
    public_usage_router.router, prefix="/api/public", tags=["Public usage"]
)
app.include_router(usage_router.router, prefix="/api/usage", tags=["Usage"])
app.include_router(nice_router.router, prefix="/api/nice", tags=["NICE Framework"])
app.include_router(
    governance_router.router, prefix="/api/governance", tags=["Governance"]
)
app.include_router(reports_router.router, prefix="/api", tags=["Reports"])
app.include_router(
    question_bank_router.router,
    prefix="/api/admin",
    tags=["Question Banks"],
)

# Optional module routers, discovered from app/modules/. Mounted AFTER the core
# routers so a module that extends a shared prefix (e.g. the exercise tester on
# /api/admin) layers on top. Present in dev; stripped per-edition by the build
# registry. Adding a module here requires no edit to this file.
module_registry.mount_routers(app)


@app.get("/")
async def root():
    return {"message": "SWOCTS Cyber Range API", "version": APP_VERSION}


@app.get("/api/version")
async def api_version():
    """Public build identity for the web interface and support reports.

    Kept independent of the database so the frontend can show the running
    version even when the health probe is degraded.
    """
    return {"version": APP_VERSION, "release": RELEASE_NAME}


@app.get("/health")
def health():
    """Health probe with a real database check.

    Sync def on purpose: FastAPI runs it in the threadpool, so the blocking
    SELECT never stalls the event loop. Returns 200/healthy when the DB
    answers, 503/degraded when it does not, so load balancers and container
    healthchecks see actual readiness instead of a static string.
    """
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as e:
        logger.warning("Health check: database probe failed: %s", str(e).split("\n")[0])
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "database": "down"},
        )
    return {"status": "healthy", "database": "up", "version": APP_VERSION}


