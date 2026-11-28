"""ORM model for the learner's lab evidence submission.

A row per learner per lab. The automated `test.steps` prove the sample is
solvable; this object holds the reasoning a human grades (notebook, timeline,
findings, detection rule, ATT&CK mapping). Drafts are edited in place and a
resubmission bumps ``attempt_count`` rather than creating a new row.
"""

from app.database import Base
from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import relationship


class LabSubmission(Base):
    __tablename__ = "lab_submissions"

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    lab_id = Column(Integer, ForeignKey("labs.id", ondelete="CASCADE"), nullable=False, index=True)
    # Ties the artifact to the lab run it was written against. Kept when the
    # session is reaped so the submission stays readable.
    session_id = Column(
        Integer, ForeignKey("lab_sessions.id", ondelete="SET NULL"), nullable=True
    )
    # draft | submitted | graded. Plain string, matching the other status
    # columns in this schema rather than a database enum type.
    status = Column(
        String(16), nullable=False, default="draft", server_default="draft", index=True
    )
    verdict = Column(String(64), nullable=True)  # e.g. phishing, production-host, critical
    confidence = Column(String(10), nullable=True)  # low | medium | high

    # Canonical JSON in Text columns, the same convention as assessment_criteria.
    notebook_json = Column(Text, nullable=True)
    timeline_json = Column(Text, nullable=True)
    findings_json = Column(Text, nullable=True)
    detection_text = Column(Text, nullable=True)
    attack_mapping_json = Column(Text, nullable=True)

    attempt_count = Column(Integer, nullable=False, default=0, server_default=text("0"))
    submitted_at = Column(DateTime, nullable=True)

    graded_by_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    graded_at = Column(DateTime, nullable=True)
    score = Column(Integer, nullable=True)  # 0-100
    feedback = Column(Text, nullable=True)

    user = relationship("User", foreign_keys=[user_id])
    lab = relationship("Lab")
    session = relationship("LabSession")
    graded_by = relationship("User", foreign_keys=[graded_by_id])

    __table_args__ = (
        UniqueConstraint("user_id", "lab_id", name="uq_lab_submission_user_lab"),
        Index("ix_lab_submissions_lab_status", "lab_id", "status"),
    )
