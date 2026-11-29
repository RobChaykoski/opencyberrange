"""Lab issue reports (5.63.2)."""

from __future__ import annotations

import uuid

import pytest

from app.auth import get_password_hash
from app.models import LabIssue, User
from app.services import lab_issues


def _user(db, role="student") -> User:
    suffix = uuid.uuid4().hex[:8]
    user = User(
        username=f"issue_{suffix}",
        email=f"issue_{suffix}@example.edu",
        hashed_password=get_password_hash(uuid.uuid4().hex),
        is_active=True,
        role=role,
        is_approved=True,
        institution_id="default",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _cleanup(db, users):
    ids = [user.id for user in users]
    db.query(LabIssue).filter(LabIssue.user_id.in_(ids)).delete(synchronize_session=False)
    for user in users:
        db.delete(user)
    db.commit()


def test_short_message_is_refused():
    assert lab_issues.validate(category="bug", message="nope")
    assert lab_issues.validate(category="bug", message="The flag is not accepted") == []


def test_unknown_category_is_refused():
    assert lab_issues.validate(category="rant", message="A clear description here")


def test_create_records_the_lab_and_step(db_session, test_user):
    try:
        row = lab_issues.create(
            db_session,
            test_user,
            lab_slug="linux-1-1-ssh-service-detection",
            step="Flag submission",
            category="bug",
            message="The flag is rejected even though the output matches.",
        )
        assert row.lab_slug == "linux-1-1-ssh-service-detection"
        assert row.step == "Flag submission"
        assert row.status == "open"
        assert row.user_id == test_user.id
    finally:
        _cleanup(db_session, [test_user])


def test_anonymous_report_hides_the_reporter(db_session, test_user):
    try:
        row = lab_issues.create(
            db_session,
            test_user,
            lab_slug="linux-1-1-ssh-service-detection",
            category="confusion",
            message="I could not tell which machine to use.",
            is_anonymous=True,
        )
        assert row.user_id is None
        assert lab_issues.payload(row, include_reporter=True).get("reporter_id") is None
    finally:
        db_session.query(LabIssue).filter(LabIssue.is_anonymous.is_(True)).delete()
        db_session.commit()
        _cleanup(db_session, [test_user])


def test_staff_can_list_and_close_issues(db_session):
    instructor = _user(db_session, "instructor")
    learner = _user(db_session)
    try:
        row = lab_issues.create(
            db_session,
            learner,
            lab_slug="linux-1-1-ssh-service-detection",
            category="bug",
            message="The workbook link opens the wrong page.",
        )
        listed = lab_issues.for_staff(db_session, instructor)
        assert any(item.id == row.id for item in listed)

        closed = lab_issues.update_status(db_session, row, "fixed", "Link corrected")
        assert closed.status == "fixed"
        assert closed.resolution_note == "Link corrected"
    finally:
        _cleanup(db_session, [instructor, learner])


def test_reporting_requires_authentication(client):
    assert client.post("/api/issues", json={"lab_slug": "x", "message": "x" * 20}).status_code == 401
    assert client.get("/api/issues").status_code == 401
