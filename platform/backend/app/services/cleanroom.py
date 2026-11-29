"""Local clean room with an optional external enclave for sharing (Release 6.6).

The local clean room is a request-scoped dataset written to a private file with
mode 0600 and removed when the session closes, expires, or is shared. It holds
only the fields an approved request names. Sharing is opt-in per session and
sends the same projected dataset to an external clean room over an
HMAC-signed request; the platform never broadens the dataset to do it.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import settings
from app.models import (
    CleanroomSession,
    EvidenceRecord,
    ResearchRequest,
)
from app.services.research_requests import (
    approved_fields,
    institution_approved,
    learner_approved,
    parse_list,
)

# An approved request may copy these fields and nothing else. A name outside the
# set is reported as unavailable instead of being silently dropped.
PROJECTABLE = frozenset(
    {
        "learner_id",
        "course_id",
        "source_type",
        "source_id",
        "rubric_id",
        "rubric_version",
        "confidence",
        "status",
        "collected_at",
        "artifact_sha256",
        "competency_ids",
    }
)

DEFAULT_TTL_HOURS = 24


class CleanroomError(Exception):
    def __init__(self, code: str, message: str, status: int = 409) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def root_dir() -> Path:
    configured = str(getattr(settings, "CLEANROOM_ROOT", "") or "").strip()
    root = Path(configured) if configured else Path(os.gettempdir()) / "ocr-cleanroom"
    root.mkdir(parents=True, exist_ok=True)
    return root


def project(record: EvidenceRecord, fields: list[str]) -> dict:
    values: dict[str, object] = {
        "learner_id": record.learner_id,
        "course_id": record.course_id,
        "source_type": record.source_type,
        "source_id": record.source_id,
        "rubric_id": record.rubric_id,
        "rubric_version": record.rubric_version,
        "confidence": record.confidence,
        "status": record.status,
        "collected_at": record.collected_at.isoformat()
        if record.collected_at
        else None,
        "artifact_sha256": record.artifact_sha256,
        "competency_ids": [link.competency_id for link in record.competencies],
    }
    return {field: values[field] for field in fields if field in values}


def course_ids(request: ResearchRequest) -> list[int]:
    return [int(item) for item in parse_list(request.courses_json) if str(item).isdigit()]


def build_dataset(db: Session, request: ResearchRequest) -> dict:
    fields = approved_fields(request)
    unavailable = [field for field in fields if field not in PROJECTABLE]
    usable = [field for field in fields if field in PROJECTABLE]
    courses = course_ids(request)

    rows: list[dict] = []
    excluded_learners: set[int] = set()
    no_institution_approval: list[int] = []
    for course_id in courses:
        if not institution_approved(db, request.id, course_id):
            no_institution_approval.append(course_id)
            continue
        records = (
            db.query(EvidenceRecord)
            .options()
            .filter(EvidenceRecord.course_id == course_id)
            .order_by(EvidenceRecord.id)
            .all()
        )
        for record in records:
            if not learner_approved(db, request.id, course_id, record.learner_id):
                excluded_learners.add(record.learner_id)
                continue
            rows.append(project(record, usable))

    if no_institution_approval:
        raise CleanroomError(
            "cleanroom_not_approved",
            "The institution has not approved course(s): "
            + ", ".join(str(item) for item in no_institution_approval),
            403,
        )

    return {
        "fields": usable,
        "unavailable_fields": unavailable,
        "records": rows,
        "excluded_learners": len(excluded_learners),
    }


def _write_dataset(session: CleanroomSession, payload: dict) -> None:
    path = root_dir() / f"cleanroom-{session.id}-{uuid.uuid4().hex}.json"
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    session.dataset_path = str(path)


def open_local(
    db: Session,
    request: ResearchRequest,
    user_id: int,
    *,
    ttl_hours: int | None = None,
) -> CleanroomSession:
    if request.status != "approved":
        raise CleanroomError(
            "cleanroom_request_not_approved",
            "The research request itself is not approved yet.",
            409,
        )
    dataset = build_dataset(db, request)
    ttl = int(ttl_hours or getattr(settings, "CLEANROOM_TTL_HOURS", DEFAULT_TTL_HOURS))
    session = CleanroomSession(
        institution_id=request.institution_id,
        request_id=request.id,
        status="active",
        opened_by_id=user_id,
        expires_at=_now() + timedelta(hours=ttl),
        record_count=len(dataset["records"]),
        fields_json=json.dumps(dataset["fields"]),
        unavailable_json=json.dumps(dataset["unavailable_fields"]),
        excluded_learners=dataset["excluded_learners"],
    )
    db.add(session)
    db.flush()
    _write_dataset(session, dataset)
    db.flush()
    return session


def active_session(db: Session, request: ResearchRequest) -> CleanroomSession | None:
    session = (
        db.query(CleanroomSession)
        .filter(
            CleanroomSession.request_id == request.id,
            CleanroomSession.status == "active",
        )
        .order_by(CleanroomSession.id.desc())
        .first()
    )
    if session is None:
        return None
    if session.expires_at is not None and session.expires_at <= _now():
        close(db, session, status="expired")
        return None
    return session


def close(db: Session, session: CleanroomSession, *, status: str = "closed") -> None:
    if session.dataset_path:
        try:
            Path(session.dataset_path).unlink(missing_ok=True)
        except OSError:
            pass
        session.dataset_path = None
    session.status = status
    session.closed_at = _now()
    db.flush()


def share_external(db: Session, session: CleanroomSession) -> CleanroomSession:
    url = str(getattr(settings, "CLEANROOM_EXTERNAL_URL", "") or "").strip()
    secret = str(getattr(settings, "CLEANROOM_EXTERNAL_SECRET", "") or "").strip()
    if not url or not secret:
        raise CleanroomError(
            "cleanroom_external_not_configured",
            "No external clean room is configured. Set CLEANROOM_EXTERNAL_URL and "
            "CLEANROOM_EXTERNAL_SECRET to enable sharing.",
            409,
        )
    if not session.dataset_path or not Path(session.dataset_path).is_file():
        raise CleanroomError(
            "cleanroom_dataset_missing", "This session has no dataset to share.", 409
        )

    import requests

    body = Path(session.dataset_path).read_bytes()
    signature = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    try:
        response = requests.post(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "X-OCR-Signature": signature,
                "X-OCR-Request": str(session.request_id),
            },
            timeout=20,
        )
    except requests.RequestException as exc:
        raise CleanroomError(
            "cleanroom_external_unreachable",
            f"The external clean room could not be reached: {exc}",
            502,
        ) from exc
    if response.status_code >= 400:
        raise CleanroomError(
            "cleanroom_external_refused",
            f"The external clean room refused the dataset ({response.status_code}).",
            502,
        )
    session.external_endpoint = url
    session.external_receipt = response.text[:500]
    session.external_shared_at = _now()
    db.flush()
    return session


def payload(session: CleanroomSession) -> dict:
    return {
        "id": session.id,
        "request_id": session.request_id,
        "status": session.status,
        "opened_at": session.opened_at.isoformat() if session.opened_at else None,
        "expires_at": session.expires_at.isoformat() if session.expires_at else None,
        "closed_at": session.closed_at.isoformat() if session.closed_at else None,
        "record_count": session.record_count,
        "fields": json.loads(session.fields_json or "[]"),
        "unavailable_fields": json.loads(session.unavailable_json or "[]"),
        "excluded_learners": session.excluded_learners,
        "external_endpoint": session.external_endpoint,
        "external_shared_at": session.external_shared_at.isoformat()
        if session.external_shared_at
        else None,
    }
