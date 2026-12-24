"""Profile summary and printable transcript endpoints.

The profile page needs one authoritative view of a student's completion
record: the same certificate IDs the certificate page issues, the labs behind
them, and the achievements earned in courses. The PDF endpoint renders that
same payload so the on-screen profile and the downloaded document cannot drift
apart.
"""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from app.ratelimit import create_limiter
from sqlalchemy.orm import Session, joinedload

from app.auth import enforce_not_impersonating, get_current_active_user
from app.database import get_db
from app.services.audit import log_admin_action, AuditActions
from app.services.export_labels import export_metadata, html_with_labels, markdown_with_labels
from app.models import (
    Achievement,
    Course,
    CourseEnrollment,
    Lab,
    LabCompletion,
    Level,
    Track,
    User,
)
from app.routers.curriculum import (
    _is_lab_visible,
    build_level_certificate,
    get_accessible_exclusive_lab_ids,
    get_user_completions,
)
from app.services.achievements import (
    ACHIEVEMENT_DESCRIPTIONS,
    HIDDEN_ACHIEVEMENT_TYPES,
    resolve_achievement_icon,
    resolve_achievement_label,
)
from app.services.career_explorer import build_career_atlas
from app.services.career_assessment import public_questions, score_answers
from app.services.learning_opportunities import credentials_for_user
from app.consent import service as consent_service
from app.consent.dependencies import consent_detail
from app.services.competency_assessment import build_competency_assessment_profile
from app.services.cyber_gps import build_gps
from app.services.role_readiness import build_role_readiness, roles_catalogue
from app.services.career_profile import (
    build_career_dossier,
    render_html as render_career_html,
    render_markdown as render_career_markdown,
)
from app.services.feature_flags import advanced_dna_insights_enabled
from app.services.learner_snapshots import (
    get_snapshot,
    list_snapshots,
    record_snapshot,
    snapshot_meta,
    snapshot_payload,
)
from app.services.portfolio import (
    build_portfolio,
    render_html as render_portfolio_html,
    render_markdown as render_portfolio_markdown,
)
from app.services.profile_report import generate_profile_transcript
from app.services.skill_momentum import build_momentum
from app.services.curriculum_manifest import chapter_label
from app.services.skill_dna import build_skill_dna
from app.services.growth_velocity import build_growth_velocity
from app.services.titles import equip_title

router = APIRouter(dependencies=[Depends(enforce_not_impersonating)])
limiter = create_limiter()


class TitleUpdate(BaseModel):
    title: Optional[str] = None


class GpsRequest(BaseModel):
    """Optional GPS answers. They are used for this response and never stored."""

    answers: dict[str, str] = Field(default_factory=dict)


class CareerAssessmentRequest(BaseModel):
    """Short career-direction answers. Used for this response only."""

    answers: dict[str, int] = Field(default_factory=dict)


def _iso(value: Optional[datetime]) -> Optional[str]:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat()


def _build_profile_summary(db: Session, current_user: User) -> dict:
    """Collect certificates, completion details, and course achievements."""
    tracks = db.query(Track).options(
        joinedload(Track.levels).joinedload(Level.labs).load_only(
            Lab.id,
            Lab.name,
            Lab.slug,
            Lab.sort_order,
            Lab.visibility,
            Lab.is_active,
            Lab.created_by,
            Lab.category,
            Lab.level_id,
        )
    ).filter(Track.is_active == True).order_by(Track.sort_order, Track.id).all()

    completed_ids = get_user_completions(db, current_user.id)
    accessible_course_lab_ids = get_accessible_exclusive_lab_ids(db, current_user.id)

    completion_rows = db.query(LabCompletion).options(
        joinedload(LabCompletion.lab).joinedload(Lab.level).joinedload(Level.track)
    ).filter(
        LabCompletion.user_id == current_user.id,
        LabCompletion.flag_submitted.isnot(None),
        LabCompletion.flag_submitted != "",
    ).all()
    completion_by_lab = {row.lab_id: row for row in completion_rows}

    certificates = []
    track_summaries = []
    completion_details = []
    total_labs = 0
    total_completed = 0

    for track in tracks:
        track_total = 0
        track_completed = 0
        level_summaries = []

        for level in sorted(track.levels, key=lambda item: item.level_number):
            visible_labs = [
                lab for lab in sorted(level.labs, key=lambda item: (item.sort_order or 0, item.id))
                if _is_lab_visible(lab, current_user, accessible_course_lab_ids)
            ]
            if not visible_labs:
                continue

            completed_labs = [lab for lab in visible_labs if lab.id in completed_ids]
            track_total += len(visible_labs)
            track_completed += len(completed_labs)
            total_labs += len(visible_labs)
            total_completed += len(completed_labs)

            certificate = build_level_certificate(
                db,
                current_user,
                track,
                level,
                visible_labs,
                completed_ids,
                include_qr=False,
            )
            if certificate:
                certificates.append(certificate)

            for lab in visible_labs:
                row = completion_by_lab.get(lab.id)
                if not row:
                    continue
                completion_details.append({
                    "lab_id": lab.id,
                    "lab_name": lab.name,
                    "lab_slug": lab.slug,
                    "difficulty": lab.difficulty,
                    "category": lab.category,
                    "workbook": lab.workbook,
                    "track_name": track.name,
                    "track_slug": track.slug,
                    "level_number": level.level_number,
                    "level_name": level.name,
                    "chapter_id": lab.chapter_id,
                    "chapter_name": lab.chapter_name,
                    "chapter_label": chapter_label(lab.chapter_id),
                    "primary_competency": lab.primary_competency,
                    "framework_refs": lab.framework_refs_list,
                    "measurable_outcome": lab.measurable_outcome,
                    "completed_at": _iso(row.completed_at),
                    "attempts": row.attempts or 0,
                    "hints_used": row.hints_used or 0,
                    "time_spent_minutes": row.time_spent_minutes,
                })

            level_summaries.append({
                "id": level.id,
                "level_number": level.level_number,
                "level_name": level.name,
                "total_labs": len(visible_labs),
                "completed_labs": len(completed_labs),
                "is_complete": len(completed_labs) == len(visible_labs),
                "certificate_id": certificate["certificate_id"] if certificate else None,
            })

        if track_total == 0:
            continue

        track_summaries.append({
            "track_id": track.id,
            "track_name": track.name,
            "track_slug": track.slug,
            "track_color": track.color,
            "total_labs": track_total,
            "completed_labs": track_completed,
            "progress_percent": round(track_completed / track_total * 100) if track_total else 0,
            "is_complete": track_completed == track_total,
            "levels": level_summaries,
        })

    certificates.sort(key=lambda item: item.get("issued_on") or "", reverse=True)
    completion_details.sort(
        key=lambda item: item.get("completed_at") or "", reverse=True
    )

    achievement_rows = db.query(Achievement).options(
        joinedload(Achievement.course),
        joinedload(Achievement.lab),
    ).filter(
        Achievement.user_id == current_user.id
    ).order_by(Achievement.awarded_at.desc()).all()

    show_hidden = bool(getattr(current_user, "show_hidden_achievements", False))
    achievements = []
    for row in achievement_rows:
        if not show_hidden and row.achievement_type in HIDDEN_ACHIEVEMENT_TYPES:
            continue
        achievements.append({
            "id": row.id,
            "type": row.achievement_type,
            "hidden": row.achievement_type in HIDDEN_ACHIEVEMENT_TYPES,
            "label": resolve_achievement_label(db, row.achievement_type),
            "icon": resolve_achievement_icon(db, row.achievement_type),
            "description": ACHIEVEMENT_DESCRIPTIONS.get(row.achievement_type),
            "lab_name": row.lab.name if row.lab else None,
            "course_id": row.course_id,
            "course_name": row.course.name if row.course else None,
            "course_code": row.course.code if row.course else None,
            "awarded_at": _iso(row.awarded_at),
        })

    # Course achievements are a summary, not a raw feed: group by course and
    # fold repeated badge types into one entry with a count. Competition and
    # range-wide badges have no course and remain in the flat ``achievements``
    # list for the profile's "Across the range" card.
    course_groups = {}
    for item in achievements:
        course_id = item.get("course_id")
        if not course_id:
            continue
        group = course_groups.setdefault(course_id, {
            "course_id": course_id,
            "course_name": item.get("course_name"),
            "course_code": item.get("course_code"),
            "total_awards": 0,
            "unique_badges": 0,
            "latest_awarded_at": None,
            "badges": {},
        })
        group["total_awards"] += 1
        badge = group["badges"].setdefault(item["type"], {
            "type": item["type"],
            "label": item["label"],
            "icon": item["icon"],
            "description": item.get("description"),
            "count": 0,
            "latest_awarded_at": None,
        })
        badge["count"] += 1
        awarded_at = item.get("awarded_at")
        if awarded_at and (not badge["latest_awarded_at"] or awarded_at > badge["latest_awarded_at"]):
            badge["latest_awarded_at"] = awarded_at
        if awarded_at and (not group["latest_awarded_at"] or awarded_at > group["latest_awarded_at"]):
            group["latest_awarded_at"] = awarded_at

    course_achievements = []
    for group in course_groups.values():
        group["unique_badges"] = len(group["badges"])
        group["badges"] = sorted(
            group["badges"].values(),
            key=lambda badge: (-badge["count"], badge["label"].lower()),
        )
        course_achievements.append(group)
    course_achievements.sort(
        key=lambda group: group.get("latest_awarded_at") or "", reverse=True
    )

    enrollment_rows = db.query(Course, CourseEnrollment).join(
        CourseEnrollment,
        CourseEnrollment.course_id == Course.id,
    ).filter(
        CourseEnrollment.user_id == current_user.id,
    ).order_by(Course.name).all()

    courses = [{
        "id": course.id,
        "name": course.name,
        "code": course.code,
        "semester": course.semester,
        "is_active": course.is_active,
        "is_archived": course.is_archived,
    } for course, _enrollment in enrollment_rows]

    skill_dna = build_skill_dna(db, current_user)
    growth_velocity = build_growth_velocity(db, current_user)
    external_credentials = credentials_for_user(db, current_user.id)
    if advanced_dna_insights_enabled(db):
        momentum = build_momentum(db, current_user)
        next_labs = {
            row["key"]: row["next_lab"]
            for row in momentum["branches"]
            if row.get("next_lab")
        }
        skill_dna["momentum"] = momentum
        skill_dna["career_atlas"] = build_career_atlas(
            skill_dna,
            next_labs=next_labs,
            external_credentials=external_credentials,
        )

    return {
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email,
            "student_id": current_user.student_id,
            "first_name": current_user.first_name,
            "last_name": current_user.last_name,
            "display_name": current_user.display_name,
            "organization": current_user.organization,
            "role": current_user.role,
            "equipped_title": skill_dna["titles"]["equipped"],
            "created_at": _iso(current_user.created_at),
            "avatar_data": getattr(current_user, "avatar_data", None),
            "avatar_border_style": getattr(current_user, "avatar_border_style", None) or "solid",
            "avatar_border_color": getattr(current_user, "avatar_border_color", None) or "blue",
        },
        "totals": {
            "labs_total": total_labs,
            "labs_completed": total_completed,
            "progress_percent": round(total_completed / total_labs * 100) if total_labs else 0,
            "certificates": len(certificates),
            "tracks": len(track_summaries),
            "achievements": len(achievements),
            "course_achievements": len(course_achievements),
        },
        "certificates": certificates,
        "tracks": track_summaries,
        "completions": completion_details,
        "achievements": achievements,
        "course_achievements": course_achievements,
        "courses": courses,
        "skill_dna": skill_dna,
        "growth_velocity": growth_velocity,
        "external_credentials": external_credentials,
    }


@router.get("/summary", summary="Profile snapshot with certificates and completions")
@limiter.limit("60/minute")
def profile_summary(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return everything the profile page renders in one round trip."""
    return JSONResponse(
        content=_build_profile_summary(db, current_user),
        headers={"Cache-Control": "no-store"},
    )


@router.get("/skill-dna", summary="Learner Skill DNA character sheet")
@limiter.limit("60/minute")
def get_skill_dna(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the learner's six traits, class, affinities, and titles."""
    _require_consent(db, current_user, "cyber_dna")
    dna = build_skill_dna(db, current_user)
    external_credentials = credentials_for_user(db, current_user.id)
    if advanced_dna_insights_enabled(db):
        momentum = build_momentum(db, current_user)
        next_labs = {
            row["key"]: row["next_lab"]
            for row in momentum["branches"]
            if row.get("next_lab")
        }
        dna["momentum"] = momentum
        dna["career_atlas"] = build_career_atlas(
            dna,
            next_labs=next_labs,
            external_credentials=external_credentials,
        )
    return JSONResponse(
        content=dna,
        headers={"Cache-Control": "no-store"},
    )


def _safe_export_name(username: str) -> str:
    """Keep usernames inside a download filename without header surprises."""
    cleaned = "".join(
        char for char in (username or "learner")
        if char.isalnum() or char in {"-", "_", "."}
    )
    return cleaned[:60] or "learner"


def _log_career_export(request: Request, current_user: User, export_format: str):
    log_admin_action(
        action=AuditActions.USER_DATA_EXPORTED,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        target_type="career_dossier",
        target_id=current_user.id,
        details={
            "format": export_format,
            "reason": "Self-service career profile request",
        },
        ip_address=request.client.host if request.client else None,
    )


def _snapshot_headers(row) -> dict[str, str]:
    return {
        "X-OCR-Snapshot-ID": str(row.id),
        "X-OCR-Snapshot-SHA256": row.content_sha256,
    }


def _snapshot_footer(row) -> str:
    meta = snapshot_meta(row)
    return (
        "\n\n---\n\n"
        f"Report snapshot `{meta['snapshot_id']}` "
        f"({meta['created_at']}). This report is stored unchanged; "
        "later formula changes do not alter it.\n"
    )


def _with_html_footer(body: str, row) -> str:
    meta = snapshot_meta(row)
    footer = (
        '<footer class="snapshot-footer" '
        'style="margin-top:2rem;border-top:1px solid #ccc;padding-top:.5rem;'
        'font-size:.85rem;color:#555">'
        f"Report snapshot {meta['snapshot_id']} ({meta['created_at']}). "
        "This report is stored unchanged; later formula changes do not alter it."
        "</footer>"
    )
    if "</body>" in body:
        return body.replace("</body>", footer + "</body>", 1)
    return body + footer


@router.get("/career-dossier", summary="Career-profile dossier (JSON)")
@limiter.limit("30/minute")
def get_career_dossier(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the learner's career-discovery dossier as JSON."""
    _require_consent(db, current_user, "cyber_dna")
    dossier = build_career_dossier(db, current_user)
    snapshot, _ = record_snapshot(db, current_user, "career_dossier", dossier)
    _log_career_export(request, current_user, "json")
    return JSONResponse(
        content={
            **dossier,
            "export_metadata": export_metadata(),
            "snapshot": snapshot_meta(snapshot),
        },
        headers={"Cache-Control": "no-store", **_snapshot_headers(snapshot)},
    )


@router.get("/career-dossier.md", summary="Career-profile dossier (Markdown)")
@limiter.limit("20/minute")
def get_career_dossier_markdown(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Download the learner's career-discovery dossier as Markdown."""
    _require_consent(db, current_user, "cyber_dna")
    dossier = build_career_dossier(db, current_user)
    snapshot, _ = record_snapshot(db, current_user, "career_dossier", dossier)
    _log_career_export(request, current_user, "markdown")
    return Response(
        content=markdown_with_labels(render_career_markdown(dossier))
        + _snapshot_footer(snapshot),
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": (
                "attachment; filename="
                f'"career-profile-{_safe_export_name(current_user.username)}.md"'
            ),
            "Cache-Control": "no-store",
            **_snapshot_headers(snapshot),
        },
    )


@router.get("/career-dossier.html", summary="Career-profile dossier (HTML)")
@limiter.limit("20/minute")
def get_career_dossier_html(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """View or print the learner's career-discovery dossier as HTML."""
    _require_consent(db, current_user, "cyber_dna")
    dossier = build_career_dossier(db, current_user)
    snapshot, _ = record_snapshot(db, current_user, "career_dossier", dossier)
    _log_career_export(request, current_user, "html")
    return Response(
        content=_with_html_footer(
            html_with_labels(render_career_html(dossier)), snapshot
        ),
        media_type="text/html; charset=utf-8",
        headers={
            "Content-Disposition": (
                "inline; filename="
                f'"career-profile-{_safe_export_name(current_user.username)}.html"'
            ),
            "Cache-Control": "no-store",
            **_snapshot_headers(snapshot),
        },
    )


def _require_consent(db: Session, user: User, consent_type: str) -> None:
    status = consent_service.blocked_status(db, user.id, consent_type)
    if status:
        raise HTTPException(
            status_code=403,
            detail=consent_detail(consent_type, status),
            headers={"X-Consent-Status": status},
        )


def _require_portfolio(db: Session):
    if not advanced_dna_insights_enabled(db):
        raise HTTPException(
            status_code=404,
            detail="The professional portfolio is not enabled on this deployment.",
        )


def _log_portfolio_export(request: Request, current_user: User, export_format: str):
    log_admin_action(
        action=AuditActions.USER_DATA_EXPORTED,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        target_type="professional_portfolio",
        target_id=current_user.id,
        details={
            "format": export_format,
            "reason": "Self-service professional portfolio request",
        },
        ip_address=request.client.host if request.client else None,
    )


@router.get("/portfolio", summary="Professional portfolio (JSON)")
@limiter.limit("30/minute")
def get_portfolio(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the learner's professional portfolio as JSON."""
    _require_portfolio(db)
    _require_consent(db, current_user, "portfolio")
    summary = _build_profile_summary(db, current_user)
    portfolio = build_portfolio(db, current_user, summary)
    snapshot, _ = record_snapshot(db, current_user, "portfolio", portfolio)
    _log_portfolio_export(request, current_user, "json")
    return JSONResponse(
        content={
            **portfolio,
            "export_metadata": export_metadata(),
            "snapshot": snapshot_meta(snapshot),
        },
        headers={"Cache-Control": "no-store", **_snapshot_headers(snapshot)},
    )


@router.get("/portfolio.md", summary="Professional portfolio (Markdown)")
@limiter.limit("20/minute")
def get_portfolio_markdown(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Download the learner's professional portfolio as Markdown."""
    _require_portfolio(db)
    _require_consent(db, current_user, "portfolio")
    summary = _build_profile_summary(db, current_user)
    portfolio = build_portfolio(db, current_user, summary)
    snapshot, _ = record_snapshot(db, current_user, "portfolio", portfolio)
    _log_portfolio_export(request, current_user, "markdown")
    return Response(
        content=markdown_with_labels(render_portfolio_markdown(portfolio))
        + _snapshot_footer(snapshot),
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": (
                "attachment; filename="
                f'"professional-portfolio-{_safe_export_name(current_user.username)}.md"'
            ),
            "Cache-Control": "no-store",
            **_snapshot_headers(snapshot),
        },
    )


@router.get("/portfolio.html", summary="Professional portfolio (printable HTML)")
@limiter.limit("20/minute")
def get_portfolio_html(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """View or print the learner's professional portfolio as HTML."""
    _require_portfolio(db)
    _require_consent(db, current_user, "portfolio")
    summary = _build_profile_summary(db, current_user)
    portfolio = build_portfolio(db, current_user, summary)
    snapshot, _ = record_snapshot(db, current_user, "portfolio", portfolio)
    _log_portfolio_export(request, current_user, "html")
    return Response(
        content=_with_html_footer(
            html_with_labels(render_portfolio_html(portfolio)), snapshot
        ),
        media_type="text/html; charset=utf-8",
        headers={
            "Content-Disposition": (
                "inline; filename="
                f'"professional-portfolio-{_safe_export_name(current_user.username)}.html"'
            ),
            "Cache-Control": "no-store",
            **_snapshot_headers(snapshot),
        },
    )


@router.get("/snapshots", summary="Stored report snapshots")
@limiter.limit("30/minute")
def list_report_snapshots(
    request: Request,
    kind: Optional[str] = Query(
        None, pattern="^(career_dossier|portfolio)$"
    ),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """List the learner's stored reports, newest first.

    A stored report is immutable: re-downloading it returns the payload and
    factor weights captured when it was generated.
    """
    allowed = {
        "portfolio": "portfolio",
        "career_dossier": "cyber_dna",
    }
    if kind is not None:
        _require_consent(db, current_user, allowed[kind])
    rows = list_snapshots(db, current_user.id, kind=kind, limit=limit)
    if kind is None:
        visible = {
            snapshot_kind
            for snapshot_kind, consent_type in allowed.items()
            if consent_service.blocked_status(db, current_user.id, consent_type)
            is None
        }
        rows = [row for row in rows if row.kind in visible]
    return JSONResponse(
        content={"snapshots": [snapshot_meta(row) for row in rows]},
        headers={"Cache-Control": "no-store"},
    )


def _owned_snapshot(db: Session, current_user: User, snapshot_id: int):
    row = get_snapshot(db, current_user.id, snapshot_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Report snapshot not found.")
    if row.kind == "portfolio":
        _require_portfolio(db)
        _require_consent(db, current_user, "portfolio")
    else:
        _require_consent(db, current_user, "cyber_dna")
    return row


@router.get("/snapshots/{snapshot_id}", summary="Stored report snapshot")
@limiter.limit("30/minute")
def get_report_snapshot(
    request: Request,
    snapshot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return a stored report payload and the weights used to build it."""
    row = _owned_snapshot(db, current_user, snapshot_id)
    return JSONResponse(
        content={
            "snapshot": snapshot_meta(row, include_weights=True),
            "payload": snapshot_payload(row),
        },
        headers={"Cache-Control": "no-store"},
    )


@router.get("/snapshots/{snapshot_id}/markdown", summary="Stored report (Markdown)")
@limiter.limit("20/minute")
def get_report_snapshot_markdown(
    request: Request,
    snapshot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Re-render a stored report as Markdown without recomputing it."""
    row = _owned_snapshot(db, current_user, snapshot_id)
    payload = snapshot_payload(row)
    if row.kind == "career_dossier":
        body = render_career_markdown(payload)
    else:
        body = render_portfolio_markdown(payload)
    return Response(
        content=markdown_with_labels(body) + _snapshot_footer(row),
        media_type="text/markdown; charset=utf-8",
        headers={"Cache-Control": "no-store", **_snapshot_headers(row)},
    )


@router.get("/snapshots/{snapshot_id}/html", summary="Stored report (HTML)")
@limiter.limit("20/minute")
def get_report_snapshot_html(
    request: Request,
    snapshot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Re-render a stored report as printable HTML without recomputing it."""
    row = _owned_snapshot(db, current_user, snapshot_id)
    payload = snapshot_payload(row)
    if row.kind == "career_dossier":
        body = render_career_html(payload)
    else:
        body = render_portfolio_html(payload)
    return Response(
        content=_with_html_footer(html_with_labels(body), row),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-store", **_snapshot_headers(row)},
    )


@router.get("/competencies", summary="Learner competency assessment profile")
@limiter.limit("30/minute")
def get_competencies(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the learner's taxonomy evidence and assessment scores."""
    _require_portfolio(db)
    _require_consent(db, current_user, "cyber_dna")
    profile = build_competency_assessment_profile(db, current_user)
    return JSONResponse(content=profile, headers={"Cache-Control": "no-store"})


@router.get("/roles", summary="Career pathway catalogue")
@limiter.limit("30/minute")
def get_roles(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the pathway catalogue used by the role readiness selector."""
    _require_portfolio(db)
    return JSONResponse(content=roles_catalogue(), headers={"Cache-Control": "no-store"})


@router.get("/role-readiness", summary="Role readiness answer")
@limiter.limit("20/minute")
def get_role_readiness(
    request: Request,
    role: str = "soc-analyst",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Answer 'what do I need for this role?' from the learner's evidence."""
    _require_portfolio(db)
    _require_consent(db, current_user, "cyber_gps")
    summary = _build_profile_summary(db, current_user)
    try:
        readiness = build_role_readiness(db, current_user, role, summary=summary)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return JSONResponse(content=readiness, headers={"Cache-Control": "no-store"})


@router.post("/gps", summary="Optional cybersecurity GPS direction finder")
@limiter.limit("20/minute")
def post_gps(
    request: Request,
    payload: GpsRequest | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Answer 'where could I go?' from evidence, growth, and optional answers.

    Answers are accepted in the request body for this response only. They are
    not persisted, logged, or shared with the cohort.
    """
    _require_portfolio(db)
    _require_consent(db, current_user, "cyber_gps")
    summary = _build_profile_summary(db, current_user)
    answers = payload.answers if payload else {}
    gps = build_gps(db, current_user, answers=answers, summary=summary)
    return JSONResponse(content=gps, headers={"Cache-Control": "no-store"})


@router.get("/career-assessment", summary="Short career-direction questions")
def get_career_assessment(
    current_user: User = Depends(get_current_active_user),
):
    """Return eight reflection questions. No answers are stored."""
    return JSONResponse(
        content={"questions": public_questions()},
        headers={"Cache-Control": "no-store"},
    )


@router.post("/career-assessment", summary="Score a short career-direction check")
@limiter.limit("20/minute")
def post_career_assessment(
    request: Request,
    payload: CareerAssessmentRequest,
    current_user: User = Depends(get_current_active_user),
):
    """Score optional answers for this response only.

    The result is a reflection aid, not a personality test or a career decision.
    Nothing is persisted, logged, or shared with the cohort.
    """
    try:
        result = score_answers(payload.answers)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse(content=result, headers={"Cache-Control": "no-store"})


@router.put("/title", summary="Equip an unlocked achievement title")
@limiter.limit("20/minute")
def set_profile_title(
    request: Request,
    payload: TitleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Equip an unlocked title, or clear it to return to the class title."""
    try:
        result = equip_title(db, current_user, payload.title)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse(
        content={"ok": True, **result},
        headers={"Cache-Control": "no-store"},
    )


@router.get("/transcript.pdf", summary="Download a printable completion transcript")
@limiter.limit("10/minute")
def profile_transcript_pdf(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Render the profile summary as a PDF transcript."""
    summary = _build_profile_summary(db, current_user)
    competency_profile = None
    if advanced_dna_insights_enabled(db) and consent_service.blocked_status(
        db, current_user.id, "cyber_dna"
    ) is None:
        competency_profile = build_competency_assessment_profile(db, current_user)
    pdf_bytes = generate_profile_transcript(
        summary, current_user.timezone, competency_profile
    )
    filename = f"SWOCTS-Cyber-Range-Transcript-{current_user.username}.pdf"
    log_admin_action(
        action=AuditActions.USER_DATA_EXPORTED,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        target_type="transcript",
        target_id=current_user.id,
        details={"format": "pdf", "reason": "Self-service transcript request"},
        ip_address=request.client.host if request.client else None,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )
