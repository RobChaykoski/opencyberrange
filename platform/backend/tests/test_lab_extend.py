"""Targeted lab-session extension."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

import pytest

from app.models import LabSession, User


pytestmark = pytest.mark.db


def _running_session(db_session, user_id: int, lab_id: int, offset_hours: int) -> LabSession:
    now = datetime.now(timezone.utc)
    row = LabSession(
        user_id=user_id,
        lab_id=lab_id,
        status="running",
        started_at=now,
        expires_at=now + timedelta(hours=offset_hours),
    )
    db_session.add(row)
    db_session.commit()
    db_session.refresh(row)
    return row


def test_extend_with_session_id_only_extends_that_session(
    client, auth_headers, test_user, test_lab, db_session
):
    first = _running_session(db_session, test_user.id, test_lab.id, 1)
    second = _running_session(db_session, test_user.id, test_lab.id, 2)
    first_expires = first.expires_at.replace(tzinfo=timezone.utc)
    second_expires = second.expires_at.replace(tzinfo=timezone.utc)
    try:
        response = client.post(
            f"/api/labs/extend?session_id={second.id}", headers=auth_headers
        )
        assert response.status_code == 200, response.text

        db_session.expire_all()
        first_after = db_session.query(LabSession).filter(LabSession.id == first.id).one()
        second_after = db_session.query(LabSession).filter(LabSession.id == second.id).one()
        first_after_expires = first_after.expires_at.replace(tzinfo=timezone.utc)
        second_after_expires = second_after.expires_at.replace(tzinfo=timezone.utc)
        assert first_after_expires == first_expires
        assert second_after_expires - second_expires == timedelta(hours=1)
    finally:
        db_session.query(LabSession).filter(
            LabSession.id.in_([first.id, second.id])
        ).delete(synchronize_session=False)
        db_session.commit()


def test_extend_cannot_target_another_users_session(
    client, auth_headers, test_user, test_lab, db_session
):
    suffix = uuid.uuid4().hex[:10]
    other = User(
        username=f"extend_other_{suffix}",
        email=f"extend_other_{suffix}@university.edu",
        hashed_password="unused",
        is_active=True,
        is_approved=True,
        role="student",
    )
    db_session.add(other)
    db_session.commit()
    db_session.refresh(other)
    foreign = _running_session(db_session, other.id, test_lab.id, 1)
    foreign_expires = foreign.expires_at.replace(tzinfo=timezone.utc)
    try:
        response = client.post(
            f"/api/labs/extend?session_id={foreign.id}", headers=auth_headers
        )
        assert response.status_code == 404

        db_session.expire_all()
        foreign_after = (
            db_session.query(LabSession).filter(LabSession.id == foreign.id).one()
        )
        assert foreign_after.expires_at.replace(tzinfo=timezone.utc) == foreign_expires
    finally:
        db_session.query(LabSession).filter(LabSession.id == foreign.id).delete()
        db_session.query(User).filter(User.id == other.id).delete()
        db_session.commit()
