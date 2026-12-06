"""Deployment identity is local, honest, and admin-only."""

from __future__ import annotations

import json
import uuid

import pytest

from app.auth import get_password_hash
from app.models import User
from app.services import instance_identity

# Test-only fixture credential; never used outside the pytest database.
# security-delta: allow credential-like assignment
PASSWORD = "Admin#Pass123"


@pytest.fixture(autouse=True)
def _reset_identity(monkeypatch):
    for name in (
        "OCR_INSTANCE_FILE",
        "OCR_INSTANCE_NODE",
        "OCR_INSTANCE_ROLE",
        "OCR_INSTANCE_MODE",
        "OCR_INSTANCE_EXPECTED_PRIMARY",
        "OCR_INSTANCE_PROMOTED_AT",
        "OCR_INSTANCE_PROMOTED_FROM",
        "OCR_INSTANCE_NOTE",
    ):
        monkeypatch.delenv(name, raising=False)
    instance_identity.reset_cache()
    yield
    instance_identity.reset_cache()


def _write_identity(tmp_path, payload, monkeypatch):
    path = tmp_path / "identity.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    monkeypatch.setenv("OCR_INSTANCE_FILE", str(path))
    instance_identity.reset_cache()


def test_missing_identity_is_inferred_and_never_a_failover(tmp_path, monkeypatch):
    monkeypatch.setenv("OCR_INSTANCE_FILE", str(tmp_path / "missing.json"))
    instance_identity.reset_cache()

    snap = instance_identity.snapshot()

    assert snap["available"] is True
    assert snap["node"]
    assert snap["mode"] == "primary"
    assert snap["failover"] is False
    assert snap["recorded"] is False
    assert snap["source"] in {"hostname", "default"}
    assert "inferred" in snap["detail"]


def test_recorded_failover_is_reported_immediately(tmp_path, monkeypatch):
    _write_identity(
        tmp_path,
        {
            "node": "dev",
            "role": "primary",
            "mode": "failover",
            "expected_primary": "prod",
            "promoted_at": "2026-12-06T18:45:00Z",
            "promoted_from": "prod",
        },
        monkeypatch,
    )

    snap = instance_identity.snapshot()

    assert snap["node"] == "dev"
    assert snap["mode"] == "failover"
    assert snap["failover"] is True
    assert "in place of prod" in snap["detail"]


def test_primary_outside_the_expected_host_counts_as_failover(
    tmp_path, monkeypatch
):
    _write_identity(
        tmp_path,
        {
            "node": "dev",
            "role": "primary",
            "expected_primary": "prod",
        },
        monkeypatch,
    )

    snap = instance_identity.snapshot()

    assert snap["mode"] == "failover"
    assert snap["failover"] is True


def test_standby_is_not_treated_as_serving(tmp_path, monkeypatch):
    _write_identity(
        tmp_path,
        {"node": "dev", "role": "standby", "expected_primary": "prod"},
        monkeypatch,
    )

    snap = instance_identity.snapshot()

    assert snap["mode"] == "standby"
    assert snap["failover"] is False
    assert "not serving learner traffic" in snap["detail"]


def test_environment_variables_are_a_supported_source(tmp_path, monkeypatch):
    monkeypatch.setenv("OCR_INSTANCE_FILE", str(tmp_path / "missing.json"))
    monkeypatch.setenv("OCR_INSTANCE_NODE", "prod")
    monkeypatch.setenv("OCR_INSTANCE_ROLE", "primary")
    instance_identity.reset_cache()

    snap = instance_identity.snapshot()

    assert snap["node"] == "prod"
    assert snap["mode"] == "primary"
    assert snap["source"] == "environment"


def _make_admin(client, db_session):
    suffix = uuid.uuid4().hex[:8]
    admin = User(
        username=f"pytest_identity_admin_{suffix}",
        email=f"pytest_identity_admin_{suffix}@example.org",
        hashed_password=get_password_hash(PASSWORD),
        is_active=True,
        is_approved=True,
        is_admin=True,
        role="admin",
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    response = client.post(
        "/api/auth/login",
        data={"username": admin.username, "password": PASSWORD},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_student_cannot_read_the_instance_identity(client, auth_headers):
    response = client.get("/api/admin/system/identity", headers=auth_headers)

    assert response.status_code == 403


def test_admin_reads_the_local_identity(client, db_session, tmp_path, monkeypatch):
    _write_identity(
        tmp_path,
        {"node": "prod", "role": "primary", "mode": "primary"},
        monkeypatch,
    )
    headers = _make_admin(client, db_session)

    response = client.get("/api/admin/system/identity", headers=headers)

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["node"] == "prod"
    assert body["mode"] == "primary"
    assert body["failover"] is False
    assert "path" not in body
