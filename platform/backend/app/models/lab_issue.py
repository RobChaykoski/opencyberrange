"""Learner-reported lab issues (Release 5.63.2).

A report is captured where the learner is stuck: lab, step, category, and what
they saw. Reports are the input to the content backlog and, once confirmed and
fixed, to the Quality Contributor recognition.
"""

from __future__ import annotations

from sqlalchemy import (
    Boolean,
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


class LabIssue(Base):
    __tablename__ = "lab_issues"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    lab_id = Column(
        Integer, ForeignKey("labs.id", ondelete="SET NULL"), nullable=True, index=True
    )
    lab_slug = Column(String(150), nullable=False, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    course_id = Column(
        Integer, ForeignKey("courses.id", ondelete="SET NULL"), nullable=True
    )
    step = Column(String(120), nullable=True)
    category = Column(String(16), nullable=False, default="bug", server_default="bug")
    message = Column(Text, nullable=False)
    is_anonymous = Column(Boolean, nullable=False, default=False, server_default=text("false"))
    status = Column(
        String(16), nullable=False, default="open", server_default="open", index=True
    )
    resolution_note = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    lab = relationship("Lab")

    __table_args__ = (
        Index("ix_lab_issues_lab_status", "lab_slug", "status"),
        Index("ix_lab_issues_institution_created", "institution_id", "created_at"),
    )
