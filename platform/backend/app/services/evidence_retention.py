"""Resolve evidence retention and dispose of due artifacts (Release 6.5).

The existing course retention endpoints record an operator-driven purge. This
service adds the per-artifact layer: each evidence record carries a policy, the
policy resolves to a due date from the course, and a dry-run/apply disposal logs
a ``RetentionRun`` event. Legal holds are never disposed.

No new table: evidence already carries ``retention_policy`` and the course
already carries ``retention_until``. The point is to make the matrix executable
rather than a paragraph.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from dateutil.relativedelta import relativedelta
from sqlalchemy.orm import Session

from app.models import Course, EvidenceRecord, RetentionRun

# Policy -> months after the course retention date (or the artifact's collection
# date when the course has no retention date).
POLICY_MONTHS = {
    "course": 0,
    "course_plus_1y": 12,
    "course_plus_3y": 36,
}

# Policies that never auto-dispose.
HOLD_POLICIES = frozenset({"legal_hold", "program"})


def _now(value: datetime | None = None) -> datetime:
    if value is not None:
        return value
    return datetime.now(timezone.utc).replace(tzinfo=None)


def due_at(record: EvidenceRecord, course: Course | None) -> datetime | None:
    """When the institutional copy of this artifact becomes disposable.

    ``course`` and ``course_plus_*`` resolve from the course retention date,
    falling back to the artifact's collection date. A legal hold, a program
    policy, or an unknown policy returns ``None`` so the disposal job skips it.
    """
    policy = str(record.retention_policy or "course")
    if policy in HOLD_POLICIES or policy not in POLICY_MONTHS:
        return None
    base = getattr(course, "retention_until", None) or record.collected_at
    if base is None:
        return None
    return base + relativedelta(months=POLICY_MONTHS[policy])


def is_due(
    record: EvidenceRecord,
    course: Course | None,
    now: datetime | None = None,
) -> bool:
    due = due_at(record, course)
    return due is not None and due <= _now(now)


def select_due(
    db: Session,
    course_id: int,
    now: datetime | None = None,
) -> list[EvidenceRecord]:
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise ValueError(f"course not found: {course_id}")
    records = (
        db.query(EvidenceRecord)
        .filter(EvidenceRecord.course_id == course_id)
        .all()
    )
    return [record for record in records if is_due(record, course, now)]


def dispose(
    db: Session,
    course_id: int,
    *,
    actor_id: int | None,
    now: datetime | None = None,
    apply: bool = False,
    note: str = "",
) -> dict:
    """Count or delete due evidence for a course and record a RetentionRun.

    ``apply=False`` is the default: it reports what would be removed and still
    writes a preview run, so an operator can see the same numbers before acting.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise ValueError(f"course not found: {course_id}")
    due = select_due(db, course_id, now)
    counts = {
        "evidence_due": len(due),
        "evidence_deleted": 0,
        "policy_counts": {},
    }
    for record in due:
        policy = str(record.retention_policy or "course")
        counts["policy_counts"][policy] = counts["policy_counts"].get(policy, 0) + 1
    if apply:
        for record in due:
            db.delete(record)
        counts["evidence_deleted"] = len(due)
    run = RetentionRun(
        course_id=course_id,
        actor_id=actor_id,
        action="evidence_disposed" if apply else "evidence_preview",
        counts=json.dumps(counts, sort_keys=True),
        note=(note or "")[:500] or None,
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return {"run_id": run.id, **counts}
