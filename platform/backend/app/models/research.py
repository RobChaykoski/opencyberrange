"""Research requests and per-course/per-learner approvals (Release 6.5).

There is no standing research consent and no research copy at enrolment. One
request names its courses, fields, exclusions, retention, storage, and clean-room
controls. A dataset is allowed only when the institution approves the request for
each course and every included learner approves individually.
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
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class ResearchRequest(Base):
    __tablename__ = "research_requests"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    title = Column(String(200), nullable=False)
    investigator_name = Column(String(120), nullable=False)
    investigator_institution = Column(String(160), nullable=True)
    purpose = Column(Text, nullable=False)
    ethics_reference = Column(String(80), nullable=False)
    courses_json = Column(Text, nullable=False, default="[]")
    data_fields_json = Column(Text, nullable=False, default="[]")
    excluded_fields_json = Column(Text, nullable=False, default="[]")
    deidentification = Column(Text, nullable=True)
    retention_months = Column(Integer, nullable=False, default=24, server_default="24")
    storage = Column(String(160), nullable=False, default="research-clean-room")
    access_model = Column(
        String(24), nullable=False, default="clean_room", server_default="clean_room"
    )
    output_controls_json = Column(Text, nullable=False, default="{}")
    publication = Column(Text, nullable=True)
    withdrawal = Column(Text, nullable=True)
    status = Column(
        String(16), nullable=False, default="draft", server_default="draft", index=True
    )
    created_by_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    approvals = relationship(
        "ResearchApproval",
        back_populates="request",
        cascade="all, delete-orphan",
        order_by="ResearchApproval.id",
    )

    __table_args__ = (Index("ix_research_requests_status_created", "status", "created_at"),)


class ResearchApproval(Base):
    __tablename__ = "research_approvals"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    request_id = Column(
        Integer,
        ForeignKey("research_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    course_id = Column(
        Integer,
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    actor_type = Column(String(16), nullable=False)  # institution | learner
    actor_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    decision = Column(
        String(16), nullable=False, default="pending", server_default="pending"
    )
    note = Column(String(500), nullable=True)
    guardian_required = Column(
        Integer, nullable=False, default=0, server_default="0"
    )
    decided_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    request = relationship("ResearchRequest", back_populates="approvals")

    __table_args__ = (
        UniqueConstraint(
            "request_id",
            "course_id",
            "actor_type",
            "actor_id",
            name="uq_research_approval_actor_course",
        ),
        Index("ix_research_approvals_request_course", "request_id", "course_id"),
    )

class CleanroomSession(Base):
    __tablename__ = "cleanroom_sessions"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    request_id = Column(
        Integer,
        ForeignKey("research_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status = Column(
        String(16), nullable=False, default="active", server_default="active", index=True
    )
    opened_by_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    opened_at = Column(DateTime, server_default=func.now(), nullable=False)
    expires_at = Column(DateTime, nullable=True)
    closed_at = Column(DateTime, nullable=True)
    dataset_path = Column(String(500), nullable=True)
    record_count = Column(Integer, nullable=False, default=0, server_default="0")
    fields_json = Column(Text, nullable=False, default="[]", server_default="[]")
    unavailable_json = Column(Text, nullable=False, default="[]", server_default="[]")
    excluded_learners = Column(Integer, nullable=False, default=0, server_default="0")
    external_endpoint = Column(String(500), nullable=True)
    external_receipt = Column(String(500), nullable=True)
    external_shared_at = Column(DateTime, nullable=True)

    request = relationship("ResearchRequest")
