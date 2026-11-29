"""Persistent campaign state for connected journeys (Release 7.2).

Infrastructure is disposable; these rows are not. A campaign instance belongs to
one learner and one campaign, carries accepted artifacts, state, events, and
unresolved questions across connected labs.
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


class CampaignInstance(Base):
    __tablename__ = "campaign_instances"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64),
        nullable=False,
        default="default",
        server_default=text("'default'"),
        index=True,
    )
    campaign_id = Column(String(64), nullable=False, index=True)
    learner_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status = Column(
        String(16), nullable=False, default="active", server_default="active", index=True
    )
    current_stage = Column(String(64), nullable=True)
    started_at = Column(DateTime, server_default=func.now(), nullable=False)
    completed_at = Column(DateTime, nullable=True)

    artifacts = relationship(
        "CampaignArtifact", back_populates="instance", cascade="all, delete-orphan"
    )
    states = relationship(
        "CampaignState", back_populates="instance", cascade="all, delete-orphan"
    )
    events = relationship(
        "CampaignEvent",
        back_populates="instance",
        cascade="all, delete-orphan",
        order_by="CampaignEvent.id",
    )
    questions = relationship(
        "CampaignQuestion", back_populates="instance", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_campaign_instance_learner_campaign", "learner_id", "campaign_id"),
    )


class CampaignArtifact(Base):
    __tablename__ = "campaign_artifacts"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64), nullable=False, default="default", server_default="'default'"
    )
    instance_id = Column(
        Integer,
        ForeignKey("campaign_instances.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    artifact_type = Column(String(64), nullable=False, index=True)
    competency = Column(String(32), nullable=True)
    evidence_id = Column(
        Integer,
        ForeignKey("evidence_records.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    source_lab_id = Column(
        Integer, ForeignKey("labs.id", ondelete="SET NULL"), nullable=True
    )
    status = Column(
        String(16), nullable=False, default="submitted", server_default="submitted"
    )
    payload_json = Column(Text, nullable=False, default="{}", server_default="{}")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    accepted_at = Column(DateTime, nullable=True)

    instance = relationship("CampaignInstance", back_populates="artifacts")

    __table_args__ = (
        Index(
            "ix_campaign_artifact_instance_type_status",
            "instance_id",
            "artifact_type",
            "status",
        ),
    )


class CampaignState(Base):
    __tablename__ = "campaign_state"

    id = Column(Integer, primary_key=True)
    instance_id = Column(
        Integer,
        ForeignKey("campaign_instances.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    entity = Column(String(32), nullable=False)
    field = Column(String(64), nullable=False)
    value = Column(String(255), nullable=True)
    updated_at = Column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    instance = relationship("CampaignInstance", back_populates="states")

    __table_args__ = (
        UniqueConstraint(
            "instance_id", "entity", "field", name="uq_campaign_state_field"
        ),
    )


class CampaignEvent(Base):
    __tablename__ = "campaign_events"

    id = Column(Integer, primary_key=True)
    institution_id = Column(
        String(64), nullable=False, default="default", server_default="'default'"
    )
    instance_id = Column(
        Integer,
        ForeignKey("campaign_instances.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    action = Column(String(32), nullable=False)
    detail_json = Column(Text, nullable=False, default="{}", server_default="{}")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    instance = relationship("CampaignInstance", back_populates="events")

    __table_args__ = (
        Index("ix_campaign_event_instance_time", "instance_id", "created_at"),
    )


class CampaignQuestion(Base):
    __tablename__ = "campaign_questions"

    id = Column(Integer, primary_key=True)
    instance_id = Column(
        Integer,
        ForeignKey("campaign_instances.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question = Column(Text, nullable=False)
    created_by_lab_id = Column(
        Integer, ForeignKey("labs.id", ondelete="SET NULL"), nullable=True
    )
    resolution_lab_id = Column(
        Integer, ForeignKey("labs.id", ondelete="SET NULL"), nullable=True
    )
    status = Column(
        String(16), nullable=False, default="open", server_default="open", index=True
    )
    required_evidence_json = Column(Text, nullable=False, default="[]", server_default="[]")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    resolved_at = Column(DateTime, nullable=True)

    instance = relationship("CampaignInstance", back_populates="questions")
