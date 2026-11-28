"""Learner lab submissions: drafts, required sections, isolation.

The test lab's slug has no lab.yaml on disk, so the router's documented
fallback applies and the notebook is the required section.
"""

from __future__ import annotations

import uuid

import pytest

from app.auth import get_password_hash
from app.models import Lab, LabSession, LabSubmission, User

pytestmark = pytest.mark.db

PASSWORD = "Submission#Pass123"  # Test-only credential; security-delta: allow


def _put(client, headers, lab_id, **fields):
    return client.put(
        f"/api/labs/{lab_id}/submission", json=fields, headers=headers
    )


def _get(client, headers, lab_id):
    return client.get(f"/api/labs/{lab_id}/submission", headers=headers)


def _submit(client, headers, lab_id):
    return client.post(f"/api/labs/{lab_id}/submission/submit", headers=headers)


@pytest.fixture()
def other_headers(client, db_session):
    """A second learner in the same tenant, for cross-user reads."""
    suffix = uuid.uuid4().hex[:10]
    user = User(
        username=f"pytest_other_{suffix}",
        email=f"pytest_other_{suffix}@university.edu",
        hashed_password=get_password_hash(PASSWORD),
        is_active=True,
        role="student",
        is_approved=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    resp = client.post(
        "/api/auth/login",
        data={"username": user.username, "password": PASSWORD},
    )
    assert resp.status_code == 200, resp.text
    yield {"Authorization": f"Bearer {resp.json()['access_token']}"}
    db_session.query(LabSubmission).filter(LabSubmission.user_id == user.id).delete()
    db_session.query(User).filter(User.id == user.id).delete()
    db_session.commit()


def test_draft_save_and_read(client, auth_headers, test_user, test_lab, db_session):
    assert _get(client, auth_headers, test_lab.id).status_code == 404

    notebook = {"finding": "The document beacons to c2.test every 60s."}
    resp = _put(
        client,
        auth_headers,
        test_lab.id,
        notebook=notebook,
        verdict="phishing",
        confidence="medium",
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "draft"
    assert body["attempt_count"] == 0
    assert body["notebook"] == notebook
    assert body["verdict"] == "phishing"
    assert body["confidence"] == "medium"
    assert body["required_sections"] == ["notebook"]
    assert body["submitted_at"] is None

    resp = _get(client, auth_headers, test_lab.id)
    assert resp.status_code == 200, resp.text
    assert resp.json()["notebook"] == notebook

    row = (
        db_session.query(LabSubmission)
        .filter(
            LabSubmission.user_id == test_user.id,
            LabSubmission.lab_id == test_lab.id,
        )
        .one()
    )
    assert row.status == "draft"


def test_submit_requires_notebook(client, auth_headers, test_lab):
    resp = _put(client, auth_headers, test_lab.id, verdict="phishing")
    assert resp.status_code == 200, resp.text

    resp = _submit(client, auth_headers, test_lab.id)
    assert resp.status_code == 400
    assert "notebook" in resp.json()["detail"]

    # The failed attempt leaves the draft untouched.
    assert _get(client, auth_headers, test_lab.id).json()["status"] == "draft"


def test_submit_marks_submitted_and_resubmission_counts(
    client, auth_headers, test_lab
):
    _put(client, auth_headers, test_lab.id, notebook={"finding": "first pass"})

    resp = _submit(client, auth_headers, test_lab.id)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "submitted"
    assert body["attempt_count"] == 1
    assert body["submitted_at"] is not None

    # Editing a submitted row starts the next attempt without bumping the
    # counter; only submit does that.
    resp = _put(client, auth_headers, test_lab.id, notebook={"finding": "second pass"})
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "draft"
    assert resp.json()["attempt_count"] == 1

    resp = _submit(client, auth_headers, test_lab.id)
    assert resp.status_code == 200, resp.text
    assert resp.json()["attempt_count"] == 2
    assert resp.json()["status"] == "submitted"


def test_submission_is_private_to_the_learner(client, auth_headers, other_headers, test_lab):
    resp = _put(client, auth_headers, test_lab.id, notebook={"finding": "mine"})
    assert resp.status_code == 200, resp.text

    assert _get(client, auth_headers, test_lab.id).status_code == 200
    assert _get(client, other_headers, test_lab.id).status_code == 404


def test_invisible_lab_is_denied(client, auth_headers, db_session):
    suffix = uuid.uuid4().hex[:10]
    lab = Lab(
        name=f"Pytest Draft Lab {suffix}",
        slug=f"pytest-draft-{suffix}",
        compose_file="services: {}\n",
        is_active=True,
        visibility="draft",
    )
    db_session.add(lab)
    db_session.commit()
    db_session.refresh(lab)
    try:
        assert _get(client, auth_headers, lab.id).status_code == 403
        assert _put(client, auth_headers, lab.id, notebook={"finding": "x"}).status_code == 403
        assert _submit(client, auth_headers, lab.id).status_code == 403
    finally:
        db_session.query(LabSubmission).filter(LabSubmission.lab_id == lab.id).delete()
        db_session.query(LabSession).filter(LabSession.lab_id == lab.id).delete()
        db_session.query(Lab).filter(Lab.id == lab.id).delete()
        db_session.commit()

    assert _get(client, auth_headers, lab.id).status_code == 404


def test_invalid_json_string_is_rejected(client, auth_headers, test_lab):
    resp = _put(client, auth_headers, test_lab.id, notebook="{not json")
    assert resp.status_code == 400
    assert "JSON" in resp.json()["detail"]
