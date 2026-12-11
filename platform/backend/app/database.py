"""
Database connection and session management
"""

import logging
import os
import time
from functools import wraps

from sqlalchemy import create_engine, event, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.config import settings
from app.actor import get_actor

logger = logging.getLogger(__name__)

# Per-process pool sizing. The total connection ceiling is
# (DB_POOL_SIZE + DB_MAX_OVERFLOW) * uvicorn workers. Keep that below the
# PostgreSQL max_connections minus reserved slots: a 9-worker deployment with
# the old 5 + 10 defaults could ask for 135 connections against a 100 limit.
# Single-worker is the supported shape. The SPA fires a burst of dashboard,
# analytics, and admin requests on one page. The Security Center alone opens
# several panels at once, and the HTTP security-event recorder needs a
# connection while the request still holds its own. 16 + 16 leaves headroom
# for that burst on the supported single worker; scale-out deployments must
# raise PostgreSQL max_connections instead of shrinking this headroom.
_pool_size = max(1, int(os.environ.get("DB_POOL_SIZE", "16")))
_max_overflow = max(0, int(os.environ.get("DB_MAX_OVERFLOW", "16")))
# How long a request waits for a free connection before it is refused. The old
# 30 s matches the statement timeout, which means a saturated pool holds a
# request for half a minute and then fails anyway; clients retry, and the queue
# grows. Five seconds turns saturation into a fast, retryable 503 instead.
_pool_timeout = max(1, int(os.environ.get("DB_POOL_TIMEOUT_SECONDS", "5")))


def _connect_args_for(url: str, application_name: str) -> dict:
    """Connection options shared by the runtime and migrator engines."""
    args: dict = {}
    if url.startswith("postgresql"):
        # The integrity trigger uses application_name as a fallback when no
        # authenticated actor context is set: ocr-app => system, anything else
        # => unattributed (manual client). Schema work is attributed to the
        # migrator, never to a request.
        args["application_name"] = application_name
        # A runaway analytics query should not hold a pool slot for minutes.
        statement_timeout = max(
            1000, int(os.environ.get("DB_STATEMENT_TIMEOUT_MS", "30000"))
        )
        # Backstop for a session left idle mid-transaction (a slow external
        # call inside a read). It holds locks even when the request is gone;
        # the long-lived value avoids killing legitimate migration work.
        idle_timeout = max(
            1000, int(os.environ.get("DB_IDLE_TX_TIMEOUT_MS", "120000"))
        )
        args["options"] = (
            f"-c statement_timeout={statement_timeout} "
            f"-c idle_in_transaction_session_timeout={idle_timeout}"
        )
    return args


# Create database engine. This identity serves requests and must be a
# non-superuser without BYPASSRLS in production.
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=_pool_size,
    max_overflow=_max_overflow,
    pool_recycle=300,
    pool_timeout=_pool_timeout,
    # Reuse the hottest connection first. Under bursty request patterns this
    # lets the colder half of the pool age out via pool_recycle instead of
    # every worker keeping all 15 slots open to PostgreSQL.
    pool_use_lifo=True,
    connect_args=_connect_args_for(settings.DATABASE_URL, "ocr-app"),
)

# Schema identity. It owns the tables and runs Alembic/inline migrations. When
# no separate URL is configured (tests, development without role separation),
# it intentionally falls back to the runtime engine.
_schema_url = (settings.MIGRATOR_DATABASE_URL or "").strip()
if _schema_url and _schema_url != settings.DATABASE_URL:
    schema_engine = create_engine(
        _schema_url,
        pool_pre_ping=True,
        pool_size=1,
        max_overflow=0,
        pool_recycle=300,
        pool_timeout=30,
        pool_use_lifo=True,
        connect_args=_connect_args_for(_schema_url, "ocr-migrator"),
    )
else:
    schema_engine = engine

# SQLite is used by the local test suite. Enforce foreign keys there so
# ON DELETE CASCADE behaves like PostgreSQL; without this, deleted users can
# leave orphan achievements and survey events behind between tests.
if engine.dialect.name == "sqlite":
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


if engine.dialect.name == "postgresql":
    @event.listens_for(Session, "after_begin")
    def _stamp_session_tenant(session, transaction, connection):
        """Bind the session transaction to the request/job tenant for RLS.

        Authenticated requests use their server-loaded institution, background
        jobs run as the system principal, and an unauthenticated HTTP request
        gets the default institution rather than global visibility.
        """
        from app.security.tenant import rls_identity

        institution_id, system_admin = rls_identity()
        connection.execute(
            text(
                "SELECT set_config('ocr.institution_id', :institution_id, true), "
                "set_config('ocr.system_admin', :system_admin, true)"
            ),
            {"institution_id": institution_id, "system_admin": system_admin},
        )

    @event.listens_for(Session, "before_flush")
    def _stamp_actor_context(session, flush_context, instances):
        """Set the request actor for the integrity trigger before a flush.

        SET LOCAL is scoped to the current transaction, so it is re-applied on
        every flush. A system job with no actor falls back to application_name
        inside the trigger.
        """
        if session.bind is None or session.bind.dialect.name != "postgresql":
            return
        actor = get_actor()
        if not (actor.actor_type or actor.actor_id or actor.request_id):
            return
        session.connection().execute(
            text(
                "SELECT set_config('ocr.actor_type', :actor_type, true), "
                "set_config('ocr.actor_id', :actor_id, true), "
                "set_config('ocr.request_id', :request_id, true)"
            ),
            {
                "actor_type": actor.actor_type or "",
                "actor_id": "" if actor.actor_id is None else str(actor.actor_id),
                "request_id": actor.request_id or "",
            },
        )


def _deadlock_code(exc: OperationalError) -> str | None:
    """PostgreSQL SQLSTATE for a deadlock or serialization failure."""
    orig = getattr(exc, "orig", None)
    return (
        getattr(orig, "pgcode", None)
        or getattr(getattr(orig, "diag", None), "sqlstate", None)
    )


def retry_on_deadlock(func):
    """Retry a transaction-owning service function on PostgreSQL 40P01/40001.

    The wrapped function must own its transaction (it commits before it
    returns). A deadlock aborts the transaction, so the session is rolled back
    before the retry. Do not apply this to a function that runs inside a larger
    transaction: rolling back would discard the caller's pending writes.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        db = kwargs.get("db")
        if db is None:
            for arg in args:
                if isinstance(arg, Session):
                    db = arg
                    break

        for attempt in range(3):
            try:
                return func(*args, **kwargs)
            except OperationalError as exc:
                code = _deadlock_code(exc)
                if code not in ("40P01", "40001") or attempt == 2:
                    raise
                logger.warning(
                    "Retrying %s after database deadlock (%s), attempt %d/3",
                    func.__name__, code, attempt + 1,
                )
                if db is not None:
                    try:
                        db.rollback()
                    except Exception:
                        pass
                time.sleep(0.05 * (2 ** attempt))
    return wrapper


# Dependency to get database session
def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
