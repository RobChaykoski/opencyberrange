"""Learner lab submissions: drafts, required sections, isolation, grading.

The test lab's slug has no lab.yaml on disk, so the router's documented
fallback applies and the notebook is the required section.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from app.auth import get_password_hash
from app.models import (
    Course,
    CourseLabAssignment,
    Lab,
    LabSession,
    LabSubmission,
    SecurityEvent,
    User,
)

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

    # The requirements endpoint answers before a row exists and never creates
    # one. The test lab has no lab.yaml, so the notebook fallback applies.
    resp = client.get(
        f"/api/labs/{test_lab.id}/submission/requirements", headers=auth_headers
    )
    assert resp.status_code == 200, resp.text
    assert resp.json() == {
        "required_sections": ["notebook"],
        "notebook_required": True,
        "report_questions": [],
        "assessment_criteria": [],
    }
    assert _get(client, auth_headers, test_lab.id).status_code == 404
    assert (
        db_session.query(LabSubmission)
        .filter(
            LabSubmission.user_id == test_user.id,
            LabSubmission.lab_id == test_lab.id,
        )
        .count()
        == 0
    )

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


def test_requirements_read_lab_yaml(client, auth_headers, test_lab, monkeypatch):
    """Requirements and rubric come from the lab.yaml loader, not a new table."""
    from app.routers import lab_submissions

    monkeypatch.setattr(
        lab_submissions,
        "_load_lab_yaml",
        lambda _slug: {
            "evidence_required": ["flag", "artifact", "timeline"],
            "report_questions": ["Which artifact supports your timeline?"],
            "assessment_criteria": ["Submit the correct flag.", "Explain the timeline."],
        },
    )
    lab_submissions._lab_requirements.cache_clear()
    lab_submissions._lab_assessment_criteria.cache_clear()
    try:
        resp = client.get(
            f"/api/labs/{test_lab.id}/submission/requirements", headers=auth_headers
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        # "flag" is the solvability check, not a submission section.
        assert body["required_sections"] == ["notebook", "timeline"]
        assert body["notebook_required"] is True
        assert body["report_questions"] == ["Which artifact supports your timeline?"]
        assert body["assessment_criteria"] == [
            "Submit the correct flag.",
            "Explain the timeline.",
        ]
        # Reading the requirements did not create a draft row.
        assert _get(client, auth_headers, test_lab.id).status_code == 404
    finally:
        lab_submissions._lab_requirements.cache_clear()
        lab_submissions._lab_assessment_criteria.cache_clear()


# ─── Instructor queue and grading ────────────────────────────────────────────


def _login(client, user) -> dict:
    resp = client.post(
        "/api/auth/login",
        data={"username": user.username, "password": PASSWORD},
    )
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def _actor(db, role: str, institution: str = "default") -> User:
    suffix = uuid.uuid4().hex[:10]
    user = User(
        username=f"pytest_{role}_{suffix}",
        email=f"pytest_{role}_{suffix}@university.edu",
        hashed_password=get_password_hash(PASSWORD),
        is_active=True,
        is_admin=role == "admin",
        role=role,
        institution_id=institution,
        is_approved=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _course(db, instructor: User, lab: Lab, institution: str = "default") -> Course:
    suffix = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc)
    course = Course(
        name=f"Pytest Grading Course {suffix}",
        code=f"PG{suffix[:5].upper()}",
        semester="Fall",
        invite_code=f"PG-{suffix}",
        instructor_id=instructor.id,
        institution_id=institution,
        start_date=now - timedelta(days=1),
        end_date=now + timedelta(days=30),
        is_active=True,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    db.add(CourseLabAssignment(course_id=course.id, lab_id=lab.id))
    db.commit()
    return course


@pytest.fixture()
def grading(client, db_session):
    """Create instructor/admin actors and course assignments for grading tests."""

    class _Grading:
        def __init__(self):
            self.users: list[User] = []
            self.courses: list[Course] = []

        def actor(self, role: str, institution: str = "default"):
            user = _actor(db_session, role, institution)
            self.users.append(user)
            return user, _login(client, user)

        def assign(self, instructor: User, lab: Lab, institution: str = "default"):
            course = _course(db_session, instructor, lab, institution)
            self.courses.append(course)
            return course

    factory = _Grading()
    yield factory

    # Courses reference their instructor, so they go before the users.
    course_ids = [course.id for course in factory.courses]
    if course_ids:
        db_session.query(CourseLabAssignment).filter(
            CourseLabAssignment.course_id.in_(course_ids)
        ).delete(synchronize_session=False)
        db_session.query(Course).filter(
            Course.id.in_(course_ids)
        ).delete(synchronize_session=False)
    for user in factory.users:
        db_session.query(User).filter(User.id == user.id).delete()
    db_session.commit()


def _submitted(client, headers, lab_id, notebook=None) -> dict:
    resp = _put(client, headers, lab_id, notebook=notebook or {"finding": "x"})
    assert resp.status_code == 200, resp.text
    resp = _submit(client, headers, lab_id)
    assert resp.status_code == 200, resp.text
    return resp.json()


def _queue(client, headers, lab_id, status: str | None = None):
    params = {"status": status} if status else None
    return client.get(
        f"/api/admin/labs/{lab_id}/submissions", params=params, headers=headers
    )


def _grade(client, headers, submission_id, score, **fields):
    return client.post(
        f"/api/admin/submissions/{submission_id}/grade",
        json={"score": score, **fields},
        headers=headers,
    )


def test_instructor_queue_lists_submitted_work_only(
    client, auth_headers, other_headers, test_user, test_lab, grading
):
    instructor, headers = grading.actor("instructor")
    grading.assign(instructor, test_lab)
    submitted = _submitted(client, auth_headers, test_lab.id)

    # A second learner's draft stays out of the instructor queue.
    _put(client, other_headers, test_lab.id, notebook={"finding": "still working"})

    resp = _queue(client, headers, test_lab.id)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["lab"]["id"] == test_lab.id
    assert body["lab"]["assessment_criteria"] == []
    assert [row["id"] for row in body["submissions"]] == [submitted["id"]]
    row = body["submissions"][0]
    assert row["status"] == "submitted"
    assert row["user_id"] == test_user.id
    assert row["username"] == test_user.username


def test_unassigned_instructor_cannot_list_or_grade(
    client, auth_headers, test_lab, grading
):
    _, headers = grading.actor("instructor")
    submitted = _submitted(client, auth_headers, test_lab.id)

    # Not a 200 with an empty list: a denial must not reveal that rows exist.
    assert _queue(client, headers, test_lab.id).status_code == 403
    assert _grade(client, headers, submitted["id"], 90).status_code == 404

    # The learner's own view is unaffected.
    assert _get(client, auth_headers, test_lab.id).status_code == 200


def test_platform_admin_can_grade_an_unassigned_lab(
    client, auth_headers, test_lab, grading
):
    _, headers = grading.actor("admin")
    submitted = _submitted(client, auth_headers, test_lab.id)

    resp = _grade(
        client,
        headers,
        submitted["id"],
        92,
        feedback="Clear timeline.",
        verdict_override="phishing",
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "graded"
    assert body["score"] == 92
    assert body["feedback"] == "Clear timeline."
    assert body["verdict"] == "phishing"
    assert body["graded_at"] is not None
    assert body["username"]

    graded = _queue(client, headers, test_lab.id, status="graded")
    assert graded.status_code == 200
    assert [row["id"] for row in graded.json()["submissions"]] == [submitted["id"]]


def test_draft_cannot_be_graded(client, auth_headers, test_lab, grading):
    instructor, headers = grading.actor("instructor")
    grading.assign(instructor, test_lab)
    draft = _put(client, auth_headers, test_lab.id, notebook={"finding": "draft"}).json()

    resp = _grade(client, headers, draft["id"], 80)
    assert resp.status_code == 409
    assert "draft" in resp.json()["detail"]

    # The failed call left no grade behind.
    assert _get(client, auth_headers, test_lab.id).json()["status"] == "draft"
    assert _queue(client, headers, test_lab.id).json()["submissions"] == []


def test_regrade_updates_the_row_and_is_audited(
    client, auth_headers, test_lab, grading, db_session
):
    instructor, headers = grading.actor("instructor")
    grading.assign(instructor, test_lab)
    submitted = _submitted(client, auth_headers, test_lab.id)

    assert _grade(client, headers, submitted["id"], 60, feedback="First pass").status_code == 200
    resp = _grade(client, headers, submitted["id"], 90, feedback="Revised pass")
    assert resp.status_code == 200, resp.text
    assert resp.json()["score"] == 90
    assert resp.json()["feedback"] == "Revised pass"

    events = (
        db_session.query(SecurityEvent)
        .filter(
            SecurityEvent.action == "SUBMISSION_GRADED",
            SecurityEvent.target_id == str(submitted["id"]),
            # Submission ids restart per test database, so scope by the lab.
            SecurityEvent.detail.contains(test_lab.slug),
        )
        .order_by(SecurityEvent.id)
        .all()
    )
    assert len(events) == 2
    assert {event.actor_id for event in events} == {instructor.id}
    first, second = (json.loads(event.detail) for event in events)
    assert first["score"] == 60 and first["regrade"] is False
    assert second["score"] == 90
    assert second["previous_score"] == 60
    assert second["regrade"] is True
    assert second["lab_id"] == test_lab.id


def test_institution_admin_is_scoped_to_their_institution(
    client, auth_headers, test_lab, grading
):
    # The tenant derivation trigger sets a course's institution from its
    # instructor, so the owner must belong to tenant-a for the course to.
    owner, _ = grading.actor("instructor", "tenant-a")
    grading.assign(owner, test_lab, institution="tenant-a")
    _, tenant_a = grading.actor("institution_admin", "tenant-a")
    _, tenant_b = grading.actor("institution_admin", "tenant-b")
    submitted = _submitted(client, auth_headers, test_lab.id)

    assert _queue(client, tenant_a, test_lab.id).status_code == 200
    resp = _grade(client, tenant_a, submitted["id"], 75)
    assert resp.status_code == 200, resp.text
    assert _queue(client, tenant_b, test_lab.id).status_code == 403
    assert _grade(client, tenant_b, submitted["id"], 75).status_code == 404


def test_missing_lab_and_submission_are_404(client, grading):
    _, headers = grading.actor("admin")
    assert _queue(client, headers, 999999).status_code == 404
    assert _grade(client, headers, 999999, 80).status_code == 404
