"""Targeted lab-session extension."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

import pytest

from app.models import LabSession, User


pytestmark = pytest.mark.db


def _session(
    db_session,
    user_id: int,
    lab_id: int,
    offset_hours: int,
    status: str = "running",
) -> LabSession:
    now = datetime.now(timezone.utc)
    row = LabSession(
        user_id=user_id,
        lab_id=lab_id,
        status=status,
        started_at=now - timedelta(hours=1),
        stopped_at=now if status == "stopped" else None,
        expires_at=now + timedelta(hours=offset_hours),
    )
    db_session.add(row)
    db_session.commit()
    db_session.refresh(row)
    return row


def test_extend_with_session_id_does_not_fall_back_to_another_session(
    client, auth_headers, test_user, test_lab, db_session
):
    running = _session(db_session, test_user.id, test_lab.id, offset_hours=1)
    stopped = _session(db_session, test_user.id, test_lab.id, offset_hours=1, status="stopped")
    running_expires = running.expires_at.replace(tzinfo=timezone.utc)
    try:
        # Targeting a non-running session must fail instead of silently
        # extending the user's other running session.
        response = client.post(
            f"/api/labs/extend?session_id={stopped.id}", headers=auth_headers
        )
        assert response.status_code == 404

        db_session.expire_all()
        running_after = db_session.query(LabSession).filter(LabSession.id == running.id).one()
        assert running_after.expires_at.replace(tzinfo=timezone.utc) == running_expires

        # Targeting the running session extends it.
        response = client.post(
            f"/api/labs/extend?session_id={running.id}", headers=auth_headers
        )
        assert response.status_code == 200, response.text

        db_session.expire_all()
        running_after = db_session.query(LabSession).filter(LabSession.id == running.id).one()
        assert running_after.expires_at.replace(tzinfo=timezone.utc) - running_expires == timedelta(hours=1)
    finally:
        db_session.query(LabSession).filter(
            LabSession.id.in_([running.id, stopped.id])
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
    foreign = _session(db_session, other.id, test_lab.id, offset_hours=1)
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
