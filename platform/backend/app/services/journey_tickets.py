"""Journey ticket service: support is the first ticket type.

The contract shared with campaign tickets is identity and lifecycle: a readable
key, a type, a priority, open -> claimed -> resolved, an assignee, and a
resolution note. Support tickets also carry the journey stage and lab/session
they came from, which is what lets the help request appear on the learner's
journey rather than in a separate mailbox.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime, timezone

from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.models import JourneyTicket, Lab, User
from app.services import mail

logger = logging.getLogger(__name__)

FLAG_RE = re.compile(r"OCR\{[^}\n]{0,200}\}")
STATUSES = ("open", "claimed", "resolved")
PRIORITIES = ("low", "medium", "high", "critical")
TICKET_TYPES = ("support",)


class JourneyTicketError(Exception):
    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def redact(text: str) -> str:
    return FLAG_RE.sub("OCR{redacted}", text or "")


def _institution(user: User | None) -> str:
    return getattr(user, "institution_id", None) or "default"


def create_support(
    db: Session,
    user: User,
    *,
    lab_slug: str,
    message: str,
    step: str | None = None,
    contact_email: str | None = None,
    session_id: int | None = None,
    journey_stage: str = "first-lab",
) -> JourneyTicket:
    lab = db.query(Lab).filter(Lab.slug == lab_slug).first()
    clean = redact(message).strip()
    if len(clean) < 10:
        raise JourneyTicketError(
            "support_message_short", "Describe what happened in at least 10 characters."
        )
    row = JourneyTicket(
        institution_id=_institution(user),
        ticket_type="support",
        title=f"Support: {lab.name if lab else lab_slug}",
        priority="high",
        status="open",
        journey_stage=journey_stage,
        user_id=user.id,
        lab_id=lab.id if lab else None,
        lab_slug=lab_slug,
        session_id=session_id,
        step=(step or "").strip()[:120] or None,
        message=clean,
        contact_email=(contact_email or user.email or "").strip() or None,
    )
    db.add(row)
    db.flush()
    row.ticket_key = f"SUP-{row.id:06d}"
    db.commit()
    db.refresh(row)
    return row


def mine(db: Session, user: User) -> list[JourneyTicket]:
    return (
        db.query(JourneyTicket)
        .filter(
            JourneyTicket.user_id == user.id,
            JourneyTicket.ticket_type == "support",
        )
        .order_by(JourneyTicket.created_at.desc())
        .limit(50)
        .all()
    )


def queue(db: Session, institution_id: str, status: str = "open") -> list[JourneyTicket]:
    query = (
        db.query(JourneyTicket)
        .options(
            joinedload(JourneyTicket.user),
            joinedload(JourneyTicket.lab),
            joinedload(JourneyTicket.assignee),
        )
        .filter(
            JourneyTicket.institution_id == institution_id,
            JourneyTicket.ticket_type == "support",
        )
    )
    if status:
        if status not in STATUSES:
            raise JourneyTicketError("support_status_invalid", "Unknown status.")
        query = query.filter(JourneyTicket.status == status)
    return query.order_by(JourneyTicket.created_at.asc()).limit(200).all()


def claim(db: Session, admin: User, ticket_id: int, institution_id: str) -> JourneyTicket:
    row = _ticket(db, ticket_id, institution_id)
    if row.status == "resolved":
        raise JourneyTicketError("support_ticket_closed", "This ticket is already resolved.")
    if (
        row.status == "claimed"
        and row.assigned_to is not None
        and row.assigned_to != admin.id
    ):
        holder = row.assignee.username if row.assignee else "another admin"
        raise JourneyTicketError(
            "support_ticket_claimed",
            f"This ticket is already claimed by {holder}.",
            409,
        )
    row.status = "claimed"
    row.assigned_to = admin.id
    db.commit()
    db.refresh(row)
    return row


def resolve(
    db: Session,
    admin: User,
    ticket_id: int,
    institution_id: str,
    note: str = "",
) -> JourneyTicket:
    row = _ticket(db, ticket_id, institution_id)
    row.status = "resolved"
    row.assigned_to = row.assigned_to or admin.id
    row.resolution_note = (note or "").strip()[:500] or None
    row.closed_at = _now()
    db.commit()
    db.refresh(row)
    return row


def _ticket(db: Session, ticket_id: int, institution_id: str) -> JourneyTicket:
    row = (
        db.query(JourneyTicket)
        .filter(
            JourneyTicket.id == ticket_id,
            JourneyTicket.ticket_type == "support",
            JourneyTicket.institution_id == institution_id,
        )
        .first()
    )
    if row is None:
        raise JourneyTicketError("support_ticket_not_found", "Ticket not found.", 404)
    return row


def payload(row: JourneyTicket) -> dict:
    return {
        "id": row.id,
        "ticket_key": row.ticket_key,
        "ticket_type": row.ticket_type,
        "title": row.title,
        "priority": row.priority,
        "status": row.status,
        "journey_stage": row.journey_stage,
        "lab_slug": row.lab_slug,
        "lab_name": row.lab.name if row.lab else None,
        "session_id": row.session_id,
        "step": row.step,
        "message": row.message,
        "contact_email": row.contact_email,
        "user": row.user.username if row.user else None,
        "assigned_to": row.assignee.username if row.assignee else None,
        "resolution_note": row.resolution_note,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "closed_at": row.closed_at.isoformat() if row.closed_at else None,
    }


def notify(db: Session, ticket_id: int) -> int:
    """Email the operator. Best effort; the queue is the durable record."""
    row = (
        db.query(JourneyTicket)
        .options(joinedload(JourneyTicket.user), joinedload(JourneyTicket.lab))
        .filter(JourneyTicket.id == ticket_id)
        .first()
    )
    if row is None:
        return 0
    recipients = [
        email
        for (email,) in db.query(User.email)
        .filter(
            User.role.in_(("admin", "institution_admin")),
            User.is_active.is_(True),
            User.institution_id == row.institution_id,
        )
        .limit(5)
        .all()
        if email
    ]
    if not recipients:
        logger.info("Support ticket %s has no admin recipient", row.ticket_key)
        return 0

    base = (settings.PUBLIC_BASE_URL or "").rstrip("/")
    body = (
        f"Learner: {row.user.username if row.user else 'unknown'}\n"
        f"Contact: {row.contact_email or 'not provided'}\n"
        f"Lab: {row.lab_slug}\n"
        f"Stage: {row.journey_stage or 'unknown'}\n"
        f"Step: {row.step or 'not stated'}\n"
        f"Ticket: {row.ticket_key}\n"
        f"Queue: {base}/admin?tab=support\n\n"
        f"{row.message}\n"
    )
    sent = 0
    for recipient in recipients:
        try:
            if mail.send_email(
                db,
                to_email=recipient,
                subject=f"[{row.ticket_key}] Learner needs help in {row.lab_slug}",
                text_body=body,
            ):
                sent += 1
        except Exception as exc:  # noqa: BLE001 - support must never fail on mail
            logger.warning("Support notification failed for %s: %s", recipient, exc)
    return sent
