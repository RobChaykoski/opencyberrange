"""Learner-supplied external credentials and learning opportunities.

These rows are self-reported: a provider course, certification, program, or
workshop a learner completed outside OpenCyberRange. They map to career
families and competencies through ``learning-opportunities.yaml`` and act as a
supporting signal in Career GPS. They are never verified platform evidence.
"""

from __future__ import annotations

from sqlalchemy import Column, Date, DateTime, ForeignKey, Index, Integer, String, Text, func, text
from sqlalchemy.orm import relationship

from app.database import Base


class ExternalCredential(Base):
    """One self-reported external learning credential owned by a learner."""

    __tablename__ = "external_credentials"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title = Column(String(160), nullable=False)
    issuer = Column(String(160), nullable=False)
    credential_type = Column(String(32), nullable=False, default="course", server_default="course")
    opportunity_id = Column(String(80), nullable=True, index=True)
    subject = Column(String(64), nullable=True, index=True)
    credential_id = Column(String(160), nullable=True)
    credential_url = Column(String(500), nullable=True)
    earned_at = Column(Date, nullable=True)
    expires_at = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", foreign_keys=[user_id])

    __table_args__ = (
        Index("ix_external_credentials_user_earned", "user_id", "earned_at"),
    )
