"""Purpose-scoped evidence export (Release 6.5 enforcement)."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta

import pytest

from app.models import Course, CourseDataContract, EvidenceRecord, LearnerConsent
from app.services.course_data_contract import record_consent

PURPOSE = "portfolio_publication"


def _course(db, instructor) -> Course:
    suffix = uuid.uuid4().hex[:6]
    course = Course(
        name=f"Export test {suffix}",
        code=f"EXP{suffix}",
        semester="2026F",
        invite_code=f"exp-{suffix}",
        instructor_id=instructor.id,
        institution_id="default",
        start_date=datetime.utcnow() - timedelta(days=1),
        end_date=datetime.utcnow() + timedelta(days=30),
        is_active=True,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    db.add(
        CourseDataContract(
            institution_id="default",
            course_id=course.id,
            version="1.0",
            supported_modes_json='["A", "B"]',
            default_mode="A",
            required_processing_json='["grading", "platform_security"]',
            optional_processing_json='["portfolio_publication"]',
            unsupported_consequences_json='{"C": "Optional processing is unavailable."}',
        )
    )
    db.commit()
    return course


def _record(db, user, course) -> EvidenceRecord:
    row = EvidenceRecord(
        institution_id="default",
        learner_id=user.id,
        source_type="lab",
        source_id=f"lab-{uuid.uuid4().hex[:6]}",
        rubric_id="RUB-1",
        rubric_version="1",
        confidence="high",
        collected_at=datetime.utcnow(),
        provenance="test",
        formula_version="1",
        source_fingerprint=uuid.uuid4().hex,
        status="accepted",
        artifact_sha256="a" * 64,
        artifact_mime="application/json",
        artifact_size=42,
        content_text="learner private answer",
        review_notes="instructor private note",
        course_id=course.id,
        retention_policy="course",
        data_mode="A",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@pytest.fixture()
def course(db_session, test_user):
    row = _course(db_session, test_user)
    yield row
    db_session.query(EvidenceRecord).filter(EvidenceRecord.course_id == row.id).delete()
    db_session.query(LearnerConsent).filter(LearnerConsent.course_id == row.id).delete()
    db_session.query(CourseDataContract).filter(
        CourseDataContract.course_id == row.id
    ).delete()
    db_session.query(Course).filter(Course.id == row.id).delete()
    db_session.commit()


def test_export_is_refused_until_the_purpose_is_granted(client, auth_headers, course, db_session, test_user):
    _record(db_session, test_user, course)

    resp = client.get(
        f"/api/evidence/export?course_id={course.id}&purpose={PURPOSE}",
        headers=auth_headers,
    )
    assert resp.status_code == 403
    assert resp.headers["X-Error-Code"] == "evidence_purpose_denied"
    assert PURPOSE in resp.json()["detail"]


def test_granted_purpose_exports_only_learner_owned_fields(
    client, auth_headers, course, db_session, test_user
):
    _record(db_session, test_user, course)
    record_consent(
        db_session,
        learner_id=test_user.id,
        course_id=course.id,
        contract_version="1.0",
        mode="B",
        purposes={PURPOSE: "granted"},
    )
    db_session.commit()

    resp = client.get(
        f"/api/evidence/export?course_id={course.id}&purpose={PURPOSE}",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["mode"] == "B"
    assert body["purpose"] == PURPOSE
    assert body["signed"] is False
    assert body["signature"] is None
    assert body["records"]

    exported = body["records"][0]
    assert exported["artifact"]["sha256"] == "a" * 64
    assert "content_text" not in exported
    assert "review_notes" not in exported
    assert "learner" not in exported
    assert "reviewer_id" not in exported


def test_essential_purpose_needs_no_consent(client, auth_headers, course, db_session, test_user):
    _record(db_session, test_user, course)

    resp = client.get(
        f"/api/evidence/export?course_id={course.id}&purpose=grading",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["records"]


def test_export_is_scoped_to_the_caller(client, auth_headers, course, db_session, test_user):
    record_consent(
        db_session,
        learner_id=test_user.id,
        course_id=course.id,
        contract_version="1.0",
        mode="B",
        purposes={PURPOSE: "granted"},
    )
    db_session.commit()

    resp = client.get(
        f"/api/evidence/export?course_id={course.id}&purpose={PURPOSE}",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["records"] == []


def test_export_requires_authentication(client):
    assert client.get("/api/evidence/export?course_id=1").status_code == 401
