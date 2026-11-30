"""Human review state for the question bank (5.63.5).

Questions live in four places: the certification bank file, each lab's
``quiz.yaml``, a track ``_track_quiz.yaml``, and the level quiz tables. The
admin question bank aggregates them so a reviewer can read every prompt and its
answer in one place and record that a human checked it.

Review state is keyed by a stable question key and stamped with the content
hash at review time. If the prompt, options, answer, or explanation changes,
the hash no longer matches and the question reads as "changed since review",
so a stale approval never silently covers edited content.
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


class QuestionReview(Base):
    __tablename__ = "question_reviews"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    question_key = Column(String(255), nullable=False, index=True)
    source = Column(String(32), nullable=False)
    source_ref = Column(String(150), nullable=False, default="")
    content_hash = Column(String(64), nullable=False)
    status = Column(
        String(16), nullable=False, default="unreviewed", server_default="unreviewed"
    )
    note = Column(Text, nullable=True)
    reviewed_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    reviewer = relationship("User")

    __table_args__ = (
        UniqueConstraint(
            "institution_id", "question_key", name="uq_question_reviews_key"
        ),
        Index("ix_question_reviews_source", "source"),
        Index("ix_question_reviews_status", "status"),
    )
