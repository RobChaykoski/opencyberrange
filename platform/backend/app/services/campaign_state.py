"""Campaign instance state and unlock evaluation (Release 7.2).

An instance is one learner's run of a campaign. Accepted artifacts, state, and
unresolved questions persist across connected labs; containers do not.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import CampaignArtifact, CampaignEvent, CampaignInstance, CampaignQuestion
from app.models import CampaignState


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def active_instance(
    db: Session, learner_id: int, campaign_id: str
) -> CampaignInstance | None:
    return (
        db.query(CampaignInstance)
        .filter(
            CampaignInstance.learner_id == learner_id,
            CampaignInstance.campaign_id == campaign_id,
            CampaignInstance.status == "active",
        )
        .order_by(CampaignInstance.id.desc())
        .first()
    )


def start_instance(
    db: Session,
    *,
    learner_id: int,
    campaign_id: str,
    institution_id: str = "default",
    current_stage: str | None = None,
) -> CampaignInstance:
    existing = active_instance(db, learner_id, campaign_id)
    if existing is not None:
        return existing
    instance = CampaignInstance(
        institution_id=institution_id,
        campaign_id=campaign_id,
        learner_id=learner_id,
        status="active",
        current_stage=current_stage,
    )
    db.add(instance)
    db.flush()
    db.add(
        CampaignEvent(
            institution_id=institution_id,
            instance_id=instance.id,
            action="started",
            detail_json=json.dumps({"campaign_id": campaign_id}),
        )
    )
    db.flush()
    return instance


def accept_artifact(
    db: Session,
    instance: CampaignInstance,
    *,
    artifact_type: str,
    competency: str | None = None,
    evidence_id: int | None = None,
    source_lab_id: int | None = None,
    payload: dict | None = None,
) -> CampaignArtifact:
    artifact = CampaignArtifact(
        institution_id=instance.institution_id,
        instance_id=instance.id,
        artifact_type=artifact_type,
        competency=competency,
        evidence_id=evidence_id,
        source_lab_id=source_lab_id,
        status="accepted",
        payload_json=json.dumps(payload or {}, sort_keys=True),
        accepted_at=_now(),
    )
    db.add(artifact)
    db.flush()
    db.add(
        CampaignEvent(
            institution_id=instance.institution_id,
            instance_id=instance.id,
            action="artifact_accepted",
            detail_json=json.dumps(
                {
                    "artifact_type": artifact_type,
                    "competency": competency,
                    "evidence_id": evidence_id,
                },
                sort_keys=True,
            ),
        )
    )
    db.flush()
    return artifact


def set_state(
    db: Session,
    instance: CampaignInstance,
    *,
    entity: str,
    field: str,
    value: str | None,
) -> CampaignState:
    row = (
        db.query(CampaignState)
        .filter(
            CampaignState.instance_id == instance.id,
            CampaignState.entity == entity,
            CampaignState.field == field,
        )
        .first()
    )
    if row is None:
        row = CampaignState(
            instance_id=instance.id, entity=entity, field=field, value=value
        )
        db.add(row)
    else:
        row.value = value
    db.flush()
    db.add(
        CampaignEvent(
            institution_id=instance.institution_id,
            instance_id=instance.id,
            action="state_changed",
            detail_json=json.dumps(
                {"entity": entity, "field": field, "value": value}, sort_keys=True
            ),
        )
    )
    db.flush()
    return row


def state_map(db: Session, instance: CampaignInstance) -> dict[str, str | None]:
    rows = (
        db.query(CampaignState)
        .filter(CampaignState.instance_id == instance.id)
        .all()
    )
    return {f"{row.entity}.{row.field}": row.value for row in rows}


def open_question(
    db: Session,
    instance: CampaignInstance,
    *,
    question: str,
    created_by_lab_id: int | None = None,
    resolution_lab_id: int | None = None,
    required_evidence: list[str] | None = None,
) -> CampaignQuestion:
    row = CampaignQuestion(
        instance_id=instance.id,
        question=question,
        created_by_lab_id=created_by_lab_id,
        resolution_lab_id=resolution_lab_id,
        status="open",
        required_evidence_json=json.dumps(required_evidence or []),
    )
    db.add(row)
    db.flush()
    db.add(
        CampaignEvent(
            institution_id=instance.institution_id,
            instance_id=instance.id,
            action="question_opened",
            detail_json=json.dumps({"question": question}, sort_keys=True),
        )
    )
    db.flush()
    return row


def resolve_question(
    db: Session, question: CampaignQuestion, *, status: str = "resolved"
) -> CampaignQuestion:
    question.status = status
    question.resolved_at = _now()
    db.flush()
    return question


def evaluate_unlocks(
    journey: dict,
    accepted_types: set[str],
    accepted_competencies: set[str],
) -> tuple[bool, list[str]]:
    """Whether a lab's consumes/unlocks conditions are satisfied.

    Returns ``(allowed, reasons)``. ``reasons`` explains every missing condition
    so the UI can say what is still needed, not just "locked".
    """
    reasons: list[str] = []

    for item in journey.get("consumes") or []:
        if not isinstance(item, dict):
            continue
        if item.get("required") is False:
            continue
        artifact = str(item.get("artifact_type") or "")
        if artifact and artifact not in accepted_types:
            reasons.append(f"needs accepted artifact: {artifact}")
        competency = item.get("competency")
        if competency and str(competency) not in accepted_competencies:
            reasons.append(f"needs demonstrated competency: {competency}")

    unlocks = journey.get("unlocks") or {}
    all_of = unlocks.get("all_of") or []
    for condition in all_of:
        if not isinstance(condition, dict):
            continue
        artifact = str(condition.get("artifact_type") or "")
        if artifact and artifact not in accepted_types:
            reasons.append(f"unlock needs artifact: {artifact}")
        competency = str(condition.get("competency") or "")
        if competency and competency not in accepted_competencies:
            reasons.append(f"unlock needs competency: {competency}")

    any_of = unlocks.get("any_of") or []
    if any_of:
        satisfied = False
        for condition in any_of:
            if not isinstance(condition, dict):
                continue
            artifact = str(condition.get("artifact_type") or "")
            competency = str(condition.get("competency") or "")
            if artifact and artifact in accepted_types:
                satisfied = True
                break
            if competency and competency in accepted_competencies:
                satisfied = True
                break
        if not satisfied:
            reasons.append("unlock needs one of the declared alternatives")

    return (not reasons, reasons)
