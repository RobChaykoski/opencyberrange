"""Journey tickets (Pilot 2).

A journey ticket is the shared work item for the learner journey. The first
type is ``support``: the "Stuck?" control files one, the operator claims it, and
the resolution is recorded. Later types (review, remediation, follow-up) reuse
the same key, state, priority, assignment, and journey-stage fields instead of
inventing another queue.

Support tickets do not reserve capacity, so they do not write the
``capacity_ledger`` used by campaign tickets. The contract they share is the
ticket identity and lifecycle, not the capacity accounting.

Flags are redacted before storage: a learner who pastes the answer must not put
it in a support mailbox or the database in clear text.
"""

from __future__ import annotations

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class JourneyTicket(Base):
    __tablename__ = "journey_tickets"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    # Human-readable identity, assigned after the row has an id (SUP-000123).
    ticket_key = Column(String(32), nullable=True, unique=True, index=True)
    ticket_type = Column(
        String(24), nullable=False, default="support", server_default="support"
    )
    title = Column(String(160), nullable=False)
    priority = Column(
        String(16), nullable=False, default="high", server_default="high"
    )
    status = Column(
        String(16), nullable=False, default="open", server_default="open", index=True
    )
    # Where in the journey the learner was: first-lab, exercise, assessment...
    journey_stage = Column(String(64), nullable=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    lab_id = Column(Integer, ForeignKey("labs.id", ondelete="SET NULL"), nullable=True)
    lab_slug = Column(String(150), nullable=False, index=True)
    session_id = Column(Integer, nullable=True)
    step = Column(String(120), nullable=True)
    message = Column(Text, nullable=False)
    contact_email = Column(String(255), nullable=True)
    assigned_to = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolution_note = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
    closed_at = Column(DateTime, nullable=True)

    user = relationship("User", foreign_keys=[user_id])
    assignee = relationship("User", foreign_keys=[assigned_to])
    lab = relationship("Lab")

    __table_args__ = (
        Index(
            "ix_journey_tickets_institution_status",
            "institution_id",
            "status",
            "created_at",
        ),
        Index("ix_journey_tickets_user_created", "user_id", "created_at"),
        Index("ix_journey_tickets_type_status", "ticket_type", "status"),
    )
