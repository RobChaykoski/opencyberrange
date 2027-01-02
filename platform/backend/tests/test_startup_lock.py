"""Multi-worker startup bootstrap serialization."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from app import database
from app import main


class _FakeTransaction:
    def __init__(self, conn):
        self.conn = conn
        self.committed = False
        self.rolled_back = False

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True


class _FakeConnection:
    def __init__(self):
        self.statements = []
        self.commits = 0
        self.rollbacks = 0
        self.closed = False
        self.transaction = None

    def begin(self):
        self.transaction = _FakeTransaction(self)
        return self.transaction

    def execute(self, statement, params=None):
        self.statements.append((str(statement), params or {}))
        return None

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1

    def close(self):
        self.closed = True


class _FakeEngine:
    def __init__(self, dialect_name):
        self.dialect = SimpleNamespace(name=dialect_name)
        self.conn = _FakeConnection()
        self.connections = 0

    def connect(self):
        self.connections += 1
        return self.conn


def test_startup_lock_is_acquired_and_released_on_postgresql(monkeypatch):
    fake_engine = _FakeEngine("postgresql")
    monkeypatch.setattr(main, "engine", fake_engine)

    with main._serialized_startup_database():
        assert fake_engine.connections == 1
        assert fake_engine.conn.transaction.committed is True
        assert any("pg_advisory_lock" in sql for sql, _ in fake_engine.conn.statements)

    assert any("pg_advisory_unlock" in sql for sql, _ in fake_engine.conn.statements)
    assert fake_engine.conn.closed is True
    assert fake_engine.conn.rollbacks == 0


def test_startup_lock_releases_on_error_inside_context(monkeypatch):
    fake_engine = _FakeEngine("postgresql")
    monkeypatch.setattr(main, "engine", fake_engine)

    with pytest.raises(RuntimeError):
        with main._serialized_startup_database():
            raise RuntimeError("boom")

    assert any("pg_advisory_unlock" in sql for sql, _ in fake_engine.conn.statements)
    assert fake_engine.conn.closed is True


def test_startup_lock_is_a_noop_on_non_postgresql(monkeypatch):
    fake_engine = _FakeEngine("sqlite")
    monkeypatch.setattr(main, "engine", fake_engine)

    entered = False
    with main._serialized_startup_database():
        entered = True

    assert entered is True
    assert fake_engine.connections == 0


def test_startup_lock_key_is_distinct_and_wraps_bootstrap_steps():
    assert main._STARTUP_LOCK_KEY != main._SCHEMA_LOCK_KEY
    source = Path(main.__file__).read_text(encoding="utf-8")
    assert source.count("with _serialized_startup_database():") >= 2
    for marker in (
        "_run_startup_step(\"Alembic migration\", _stamp_or_upgrade_alembic)",
        "_run_startup_step(\"Integrity ledger\", _setup_integrity_ledger)",
        "_run_startup_step(\"Tenant RLS\", _apply_tenant_rls)",
        "_run_startup_step(\"Database invariants\", _apply_db_invariants)",
        "_run_startup_step(\"Security event RLS\", _ensure_security_event_rls)",
        "_run_startup_step(\"Evidence append-only guard\", _ensure_evidence_guard)",
    ):
        assert marker in source


@pytest.mark.db
def test_startup_lock_serializes_workers_on_postgresql(db_schema, monkeypatch):
    monkeypatch.setattr(main, "engine", database.engine)
    order: list[tuple[str, str]] = []
    first_entered = threading.Event()

    def worker(name: str, wait_for_first: bool = False) -> None:
        if wait_for_first:
            assert first_entered.wait(timeout=5)
        with main._serialized_startup_database():
            order.append((name, "enter"))
            if name == "one":
                first_entered.set()
            time.sleep(0.3)
            order.append((name, "exit"))

    first = threading.Thread(target=worker, args=("one",))
    second = threading.Thread(target=worker, args=("two", True))
    first.start()
    second.start()
    first.join(timeout=10)
    second.join(timeout=10)

    assert order == [
        ("one", "enter"),
        ("one", "exit"),
        ("two", "enter"),
        ("two", "exit"),
    ]
