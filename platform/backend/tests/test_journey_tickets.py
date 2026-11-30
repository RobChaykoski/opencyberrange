"""Journey tickets: the support sample.

The help request is a journey ticket, not a separate table: it carries the same
key, type, priority, status, assignment, and journey-stage fields the campaign
tickets use. These tests prove the first type works and that a pasted flag never
reaches the database in clear text.
"""

from __future__ import annotations

import uuid

import pytest

from app.auth import get_password_hash
from app.models import JourneyTicket, Lab, User
from app.services import journey_tickets


def _user(db, role="student") -> User:
    suffix = uuid.uuid4().hex[:8]
    user = User(
        username=f"help_{suffix}",
        email=f"help_{suffix}@example.edu",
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


def _lab(db) -> Lab:
    suffix = uuid.uuid4().hex[:8]
    lab = Lab(
        name=f"Help lab {suffix}",
        slug=f"help-lab-{suffix}",
        description="help request test",
        compose_file="services: {}\n",
        is_active=True,
        visibility="public",
    )
    db.add(lab)
    db.commit()
    db.refresh(lab)
    return lab


@pytest.mark.db
def test_support_ticket_is_a_journey_ticket_and_redacts_flags(db_session):
    learner = _user(db_session)
    lab = _lab(db_session)
    try:
        row = journey_tickets.create_support(
            db_session,
            learner,
            lab_slug=lab.slug,
            step="step 3",
            message="I cannot copy the value. The flag is OCR{secret_value}.",
            journey_stage="first-lab",
        )
        assert row.ticket_type == "support"
        assert row.status == "open"
        assert row.ticket_key == f"SUP-{row.id:06d}"
        assert "OCR{secret_value}" not in row.message
        assert "OCR{redacted}" in row.message
        assert row.contact_email == learner.email

        queue = journey_tickets.queue(db_session, "default")
        assert any(item.id == row.id for item in queue)

        admin = _user(db_session, "admin")
        other = _user(db_session, "admin")
        claimed = journey_tickets.claim(db_session, admin, row.id, "default")
        assert claimed.status == "claimed"
        assert claimed.assigned_to == admin.id

        with pytest.raises(journey_tickets.JourneyTicketError) as exc:
            journey_tickets.claim(db_session, other, row.id, "default")
        assert exc.value.status == 409

        # The holder may re-claim; another admin may not steal it.
        journey_tickets.claim(db_session, admin, row.id, "default")

        resolved = journey_tickets.resolve(
            db_session, admin, row.id, "default", note="Sent the workbook link."
        )
        assert resolved.status == "resolved"
        assert resolved.resolution_note.startswith("Sent")
        assert resolved.closed_at is not None
    finally:
        db_session.query(JourneyTicket).filter(JourneyTicket.lab_slug == lab.slug).delete()
        db_session.query(Lab).filter(Lab.id == lab.id).delete()
        db_session.query(User).filter(
            User.id.in_([learner.id, admin.id, other.id])
        ).delete(synchronize_session=False)
        db_session.commit()


@pytest.mark.db
def test_short_help_message_is_rejected(db_session):
    learner = _user(db_session)
    lab = _lab(db_session)
    try:
        with pytest.raises(journey_tickets.JourneyTicketError):
            journey_tickets.create_support(
                db_session, learner, lab_slug=lab.slug, message="help"
            )
    finally:
        db_session.query(JourneyTicket).filter(JourneyTicket.lab_slug == lab.slug).delete()
        db_session.query(Lab).filter(Lab.id == lab.id).delete()
        db_session.query(User).filter(User.id == learner.id).delete()
        db_session.commit()
