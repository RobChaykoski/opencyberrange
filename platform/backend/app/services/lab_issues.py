"""Learner-reported lab issues."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import Lab, LabIssue, User

CATEGORIES = frozenset({"bug", "confusion", "content", "other"})
STATUSES = frozenset({"open", "acknowledged", "fixed", "closed"})


class IssueError(Exception):
    def __init__(self, code: str, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def validate(*, category: str, message: str) -> list[str]:
    errors: list[str] = []
    if category not in CATEGORIES:
        errors.append(f"category must be one of: {', '.join(sorted(CATEGORIES))}")
    text = (message or "").strip()
    if len(text) < 10:
        errors.append("describe what happened in at least 10 characters")
    if len(text) > 2000:
        errors.append("keep the report under 2000 characters")
    return errors


def create(
    db: Session,
    user: User,
    *,
    lab_slug: str,
    step: str | None = None,
    category: str = "bug",
    message: str,
    is_anonymous: bool = False,
    course_id: int | None = None,
) -> LabIssue:
    errors = validate(category=category, message=message)
    if errors:
        raise IssueError("lab_issue_invalid", "; ".join(errors))
    slug = (lab_slug or "").strip()
    if not slug:
        raise IssueError("lab_issue_invalid", "lab_slug is required")

    lab = db.query(Lab).filter(Lab.slug == slug).first()
    row = LabIssue(
        institution_id=getattr(user, "institution_id", "default") or "default",
        lab_id=lab.id if lab else None,
        lab_slug=slug,
        user_id=None if is_anonymous else user.id,
        course_id=course_id,
        step=(step or "").strip()[:120] or None,
        category=category,
        message=message.strip(),
        is_anonymous=bool(is_anonymous),
        status="open",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def mine(db: Session, user: User) -> list[LabIssue]:
    return (
        db.query(LabIssue)
        .filter(LabIssue.user_id == user.id)
        .order_by(LabIssue.id.desc())
        .all()
    )


def for_staff(db: Session, user: User, status: str | None = None) -> list[LabIssue]:
    query = db.query(LabIssue)
    if user.role != "admin":
        query = query.filter(
            LabIssue.institution_id
            == (getattr(user, "institution_id", "default") or "default")
        )
    if status:
        query = query.filter(LabIssue.status == status)
    return query.order_by(LabIssue.id.desc()).limit(200).all()


def update_status(
    db: Session, issue: LabIssue, status: str, note: str | None = None
) -> LabIssue:
    if status not in STATUSES:
        raise IssueError("lab_issue_invalid", "unknown status")
    issue.status = status
    issue.resolution_note = (note or "").strip()[:500] or None
    issue.updated_at = _now()
    db.commit()
    db.refresh(issue)
    return issue


def payload(row: LabIssue, *, include_reporter: bool = False) -> dict:
    data = {
        "id": row.id,
        "lab_slug": row.lab_slug,
        "step": row.step,
        "category": row.category,
        "message": row.message,
        "status": row.status,
        "resolution_note": row.resolution_note,
        "is_anonymous": bool(row.is_anonymous),
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }
    if include_reporter and not row.is_anonymous and row.user_id:
        data["reporter_id"] = row.user_id
    return data
