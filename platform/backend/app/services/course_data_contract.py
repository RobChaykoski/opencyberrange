"""Per-course data contract and consent resolution (Release 6.5).

A course publishes one contract version; a learner consents to that version and
chooses a data mode. Nothing here is platform-wide: every lookup is scoped to a
course, and a learner can hold different modes in different courses.

The 6.5.2 enforcement layer calls :func:`purpose_allowed` on evidence reads and
exports. Until then the helpers are exercised by tests only.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.consent.models import ConsentEvent, ConsentState
from app.models import CourseDataContract, LearnerConsent

COURSE_CONSENT_TYPE = "course_data"

MODES = ("A", "B", "C")

# Processing required to deliver the course at all. A learner cannot decline
# these and still be graded; a course cannot accept a mode it cannot deliver.
ESSENTIAL_PURPOSES = frozenset(
    {"grading", "platform_security", "legal_obligation"}
)

OPTIONAL_PURPOSES = frozenset(
    {"institutional_retention", "portfolio_publication", "organizational_memory"}
)


def parse_json(value, fallback):
    if value is None or value == "":
        return fallback
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return fallback


def current_contract(db: Session, course_id: int) -> CourseDataContract | None:
    """The most recently published contract for a course."""
    return (
        db.query(CourseDataContract)
        .filter(CourseDataContract.course_id == course_id)
        .order_by(CourseDataContract.published_at.desc(), CourseDataContract.id.desc())
        .first()
    )


def active_consent(
    db: Session, learner_id: int, course_id: int
) -> LearnerConsent | None:
    """The learner's latest consent for the course that has not been withdrawn."""
    return (
        db.query(LearnerConsent)
        .filter(
            LearnerConsent.learner_id == learner_id,
            LearnerConsent.course_id == course_id,
            LearnerConsent.withdrawn_at.is_(None),
        )
        .order_by(LearnerConsent.granted_at.desc(), LearnerConsent.id.desc())
        .first()
    )


def effective_mode(db: Session, learner_id: int, course_id: int) -> str:
    """Consent mode, then the course default, then A."""
    consent = active_consent(db, learner_id, course_id)
    if consent is not None:
        return str(consent.mode)
    contract = current_contract(db, course_id)
    if contract is not None and contract.default_mode in MODES:
        return str(contract.default_mode)
    return "A"


def purpose_allowed(consent: LearnerConsent | None, purpose: str) -> bool:
    """Whether the learner's consent permits this purpose.

    Essential processing is always allowed. Optional purposes are allowed only
    when the consent record explicitly grants them.
    """
    purpose = str(purpose or "").strip()
    if purpose in ESSENTIAL_PURPOSES:
        return True
    if consent is None or consent.withdrawn_at is not None:
        return False
    purposes = parse_json(consent.purposes_json, {})
    return str(purposes.get(purpose, "declined")).lower() in {"granted", "required"}


def _consent_type(course_id: int) -> str:
    return f"{COURSE_CONSENT_TYPE}:{course_id}"


def _sync_state(db: Session, consent: LearnerConsent, granted: bool, now: datetime) -> None:
    consent_type = _consent_type(consent.course_id)
    state = (
        db.query(ConsentState)
        .filter(
            ConsentState.user_id == consent.learner_id,
            ConsentState.consent_type == consent_type,
        )
        .first()
    )
    if state is None:
        state = ConsentState(
            user_id=consent.learner_id,
            consent_type=consent_type,
            granted=granted,
            version=1,
            revoked_at=None if granted else now,
        )
        db.add(state)
    else:
        state.granted = granted
        state.revoked_at = None if granted else now
    db.flush()


def _log_event(
    db: Session,
    consent: LearnerConsent,
    action: str,
    detail: dict,
) -> ConsentEvent:
    event = ConsentEvent(
        user_id=consent.learner_id,
        consent_type=_consent_type(consent.course_id),
        action=action,
        consent_version=1,
        actor="self",
        reason=f"mode={consent.mode}",
        detail_json=json.dumps(detail, sort_keys=True),
    )
    db.add(event)
    db.flush()
    return event


def record_consent(
    db: Session,
    *,
    learner_id: int,
    course_id: int,
    contract_version: str,
    mode: str,
    purposes: dict,
    institution_id: str = "default",
    now: datetime | None = None,
) -> LearnerConsent:
    """Create or replace the consent row and append an audit event."""
    if mode not in MODES:
        raise ValueError(f"unknown data mode: {mode}")
    granted_at = now or datetime.now(timezone.utc).replace(tzinfo=None)
    consent = (
        db.query(LearnerConsent)
        .filter(
            LearnerConsent.learner_id == learner_id,
            LearnerConsent.course_id == course_id,
            LearnerConsent.contract_version == contract_version,
        )
        .first()
    )
    action = "grant"
    if consent is None:
        consent = LearnerConsent(
            institution_id=institution_id,
            learner_id=learner_id,
            course_id=course_id,
            contract_version=contract_version,
            mode=mode,
            purposes_json=json.dumps(purposes, sort_keys=True),
            granted_at=granted_at,
        )
        db.add(consent)
        db.flush()
    else:
        action = "grant"
        consent.mode = mode
        consent.purposes_json = json.dumps(purposes, sort_keys=True)
        consent.withdrawn_at = None
        consent.granted_at = granted_at
    _sync_state(db, consent, True, granted_at)
    _log_event(
        db,
        consent,
        action,
        {"mode": mode, "purposes": purposes, "contract_version": contract_version},
    )
    return consent


def withdraw_consent(
    db: Session,
    consent: LearnerConsent,
    *,
    purpose: str | None = None,
    now: datetime | None = None,
) -> ConsentEvent:
    """Withdraw one optional purpose, or the whole consent."""
    withdrawn_at = now or datetime.now(timezone.utc).replace(tzinfo=None)
    if purpose is None:
        consent.withdrawn_at = withdrawn_at
        action = "revoke"
        _sync_state(db, consent, False, withdrawn_at)
    else:
        purposes = parse_json(consent.purposes_json, {})
        purposes[purpose] = "declined"
        consent.purposes_json = json.dumps(purposes, sort_keys=True)
        action = "revoke"
    return _log_event(
        db,
        consent,
        action,
        {"purpose": purpose, "withdrawn_at": withdrawn_at.isoformat()},
    )
