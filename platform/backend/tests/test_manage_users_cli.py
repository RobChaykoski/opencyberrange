"""Operator CLI: policy, audit, and session revocation.

The CLI is a second front door to the same account state as the admin API, so
these tests assert the properties that make it safe rather than the formatting
of its output.
"""

from __future__ import annotations

import argparse
import json
from types import SimpleNamespace

import pytest

from app.scripts import manage_users as cli
from app.schemas import _password_policy_error


class _Query:
    def __init__(self, count: int):
        self._count = count

    def filter(self, *_args, **_kwargs):
        return self

    def count(self):
        return self._count

    def first(self):
        return None


class _Session:
    def __init__(self, admins: int = 2):
        self.admins = admins
        self.committed = False

    def query(self, *_args, **_kwargs):
        return _Query(self.admins)

    def commit(self):
        self.committed = True

    def close(self):
        pass


def _user(**overrides):
    values = {
        "id": 7,
        "username": "alice",
        "email": "alice@example.test",
        "first_name": "Alice",
        "last_name": "Tester",
        "role": "student",
        "is_active": True,
        "is_locked": False,
        "failed_attempts": 0,
        "locked_at": None,
        "must_change_password": False,
        "hashed_password": "x",
        "password_rehashed_at": None,
        "security_version": 3,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_generated_password_satisfies_the_application_policy():
    for _ in range(25):
        password = cli.generate_password()
        assert len(password) >= 12
        assert _password_policy_error(password) is None


def test_generated_password_honours_the_requested_length():
    assert len(cli.generate_password(32)) == 32


def test_unknown_role_is_rejected():
    with pytest.raises(cli.CommandError):
        cli.change_role(_Session(), _user(), "superuser")


def test_last_active_admin_cannot_be_demoted():
    with pytest.raises(cli.CommandError) as excinfo:
        cli.change_role(
            _Session(admins=1), _user(role="admin", is_active=True), "instructor"
        )
    assert "last active administrator" in str(excinfo.value)


def test_last_active_admin_cannot_be_disabled():
    with pytest.raises(cli.CommandError):
        cli.set_active(_Session(admins=1), _user(role="admin", is_active=True), False)


def test_reset_revokes_sessions_and_audits_without_the_password(monkeypatch):
    calls = {"revoked": [], "audited": []}

    async def allow(_db, _password):
        return None

    monkeypatch.setattr(cli.password_breach, "enforce_password_breach_check", allow)
    monkeypatch.setattr(
        cli, "revoke_all_user_tokens", lambda username: calls["revoked"].append(username)
    )
    monkeypatch.setattr(
        cli.security_events,
        "record",
        lambda event_type, **kwargs: calls["audited"].append((event_type, kwargs)),
    )

    user = _user(role="instructor")
    password = cli.generate_password()
    db = _Session()

    cli.reset_password(db, user, password, force_change=False)

    assert db.committed is True
    assert calls["revoked"] == ["alice"]
    assert calls["audited"][0][0] == "auth.password_reset"
    detail = json.dumps(calls["audited"][0][1]["detail"])
    assert password not in detail
    assert "sessions_revoked" in detail
    # A privileged account rotates again at next sign-in even without --force.
    assert user.must_change_password is True
    # The security version bump invalidates tokens issued before the reset.
    assert user.security_version == 4


def test_reset_rejects_a_password_that_fails_policy(monkeypatch):
    async def allow(_db, _password):
        return None

    monkeypatch.setattr(cli.password_breach, "enforce_password_breach_check", allow)
    monkeypatch.setattr(cli, "revoke_all_user_tokens", lambda _username: None)
    monkeypatch.setattr(cli.security_events, "record", lambda *_a, **_k: None)

    with pytest.raises(cli.CommandError):
        cli.reset_password(_Session(), _user(), "short", force_change=False)


def test_password_may_not_come_from_a_non_interactive_stdin():
    args = argparse.Namespace(generate=False, password_stdin=False, length=20)
    stdin = SimpleNamespace(isatty=lambda: False)
    import sys

    original = sys.stdin
    sys.stdin = stdin
    try:
        with pytest.raises(cli.CommandError) as excinfo:
            cli._read_password(args)
    finally:
        sys.stdin = original
    assert "--generate" in str(excinfo.value)


def test_password_stdin_reads_one_line():
    args = argparse.Namespace(generate=False, password_stdin=True, length=20)
    import io
    import sys

    original = sys.stdin
    sys.stdin = io.StringIO("From-Stdin-9\nignored\n")
    try:
        password, generated = cli._read_password(args)
    finally:
        sys.stdin = original
    assert password == "From-Stdin-9"
    assert generated is False


def test_operator_falls_back_when_the_container_has_no_user(monkeypatch):
    for key in ("OC_OPERATOR", "SUDO_USER", "USER", "LOGNAME"):
        monkeypatch.delenv(key, raising=False)

    def fail():
        raise OSError("No username set in the environment")

    monkeypatch.setattr(cli.getpass, "getuser", fail)
    assert cli._operator() == "unknown"


def test_audit_failure_does_not_undo_the_operation(monkeypatch):
    def boom(*_args, **_kwargs):
        raise RuntimeError("security event store unavailable")

    monkeypatch.setattr(cli.security_events, "record", boom)
    # Must not raise: the password is already committed by this point.
    cli._audit("auth.password_reset", _user(), {"sessions_revoked": True})
