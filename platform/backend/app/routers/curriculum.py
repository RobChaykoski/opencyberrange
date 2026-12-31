"""
Exercises routes for learning tracks, progress tracking, and flag submission
"""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request, Response
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone, timedelta
from typing import List, Optional
import hashlib
import hmac
import json
import logging
import re

from app.ratelimit import create_limiter
from app.services.export_labels import apply_pdf_metadata

from app.database import get_db, SessionLocal
from app.models import (
    User,
    Track,
    Level,
    Lab,
    LabCompletion,
    FlagAttempt,
    LabSession,
    Course,
    CourseEnrollment,
    CourseLabAssignment,
    CourseCompletionReset,
    Achievement,
    CompetitionLab,
)
from app.auth import get_current_active_user
from app.services.competency_model import mapping_for_lab
from app.services.docker_manager import DockerManager
from app.services.lab_text import render_lab_text
from app.services.curriculum_manifest import chapter_label
from app.services.learning_metadata import aggregate_difficulty
from app.services.role_readiness import role_track_slugs
from app.services.activity import log_activity, EventTypes
from app.services import competency_reviews, settings_service
from app.config import settings
from app.services.achievements import (
    competition_achievement_parts,
    resolve_achievement_icon,
    resolve_achievement_label,
)
from app.services.event_certificates import verify_event_certificate
from app.schemas import FlagSubmitRequest



logger = logging.getLogger(__name__)
router = APIRouter()
limiter = create_limiter()

docker_manager = DockerManager()


# ==================== Helper Functions ====================

# Certificate IDs are ASCII-only: OCR-<track prefix>-L<level>-<hex digest>.
# [0-9] plus re.ASCII keeps Unicode digits (Arabic-Indic, Devanagari, etc.)
# from being parsed as a level number, while emoji, kanji, fullwidth letters,
# whitespace, and punctuation are rejected before any database lookup.
_CERTIFICATE_ID_MAX_LENGTH = 40
# Short, readable track codes for certificate IDs. Without this the ID slices the
# first eight characters, so beginning-cybersecurity becomes "BEGINNIN".
_CERTIFICATE_TRACK_CODES = {
    "beginning-cybersecurity": "BEG",
}
_CERTIFICATE_ID_RE = re.compile(
    r"^OCR-([A-Z0-9-]{1,8})-L([0-9]{2})-([A-F0-9]{10})$",
    re.ASCII,
)


def parse_certificate_id(certificate_id: str):
    """Return the match for a valid certificate ID, or None.

    Validation is deliberately strict and ASCII-only. The caller treats a
    missing match as a client error rather than allowing a malformed value to
    reach the database or be echoed back in the verification result.
    """
    if not isinstance(certificate_id, str):
        return None
    if len(certificate_id) > _CERTIFICATE_ID_MAX_LENGTH:
        return None
    return _CERTIFICATE_ID_RE.fullmatch(certificate_id)


def _json_list(raw):
    try:
        value = json.loads(raw) if raw else []
        return value if isinstance(value, list) else []
    except Exception:
        return []


def get_user_completions(db: Session, user_id: int) -> set:
    """Get set of completed lab IDs for user (only counts actual flag submissions)"""
    completions = db.query(LabCompletion.lab_id).filter(
        LabCompletion.user_id == user_id,
        LabCompletion.flag_submitted.isnot(None),
        LabCompletion.flag_submitted != ""
    ).all()
    return {c.lab_id for c in completions}


def lab_order_key(lab):
    """Deterministic ordering for labs in a level.

    ``sort_order`` is nullable and admin-created labs used to be written with
    ``0``, which tied them with the first lab in the level. Ties were broken by
    whatever order the database returned, so the "previous lab" in the unlock
    check and the order shown in the UI could disagree. That made a completed
    level sometimes look locked. Tie-break by primary key so every caller sees
    the same order on every request.
    """
    return (
        lab.sort_order if lab.sort_order is not None else 10 ** 9,
        lab.id,
    )


def is_lab_unlocked(
    db: Session,
    user_id: int,
    lab: Lab,
    completed_ids: set,
    user_is_admin: bool = False,
    visible_lab_ids: Optional[set] = None,
) -> bool:
    """Check if user can access this lab based on prerequisites.

    ``visible_lab_ids`` is the set of labs the user can actually see in this
    track. Prerequisites are limited to that set: a draft or course-only lab
    that is hidden from the student can never be completed, so counting it
    would permanently lock every lab that follows it. Callers that omit the
    set keep the previous (unfiltered) behaviour.
    """

    # Admin users bypass all prerequisites
    if user_is_admin:
        return True
    
    if not lab.level_id:
        # Labs without levels are always unlocked
        return True

    level = lab.level

    # Non-sequential tracks unlock all labs regardless of completion
    if not getattr(level.track, 'sequential', True):
        return True

    track_levels = sorted(level.track.levels, key=lambda l: l.level_number)
    
    # Labs that count as prerequisites: active, and visible to this user when
    # the caller supplied a visibility set (skip inactive/hidden labs).
    level_labs = sorted(
        [
            l for l in level.labs
            if l.is_active and (visible_lab_ids is None or l.id in visible_lab_ids)
        ],
        key=lab_order_key,
    )
    
    # If no active labs in level, unlock this lab (edge case)
    if not level_labs:
        return True
    
    # First active lab in first level is always unlocked
    if level == track_levels[0] and lab == level_labs[0]:
        return True
    
    # Find this lab's position in the active labs list
    lab_index = next((i for i, l in enumerate(level_labs) if l.id == lab.id), -1)
    
    # If lab not found in active labs, it might be inactive - unlock it for admins, lock for others
    if lab_index == -1:
        return False
    
    # If not first in level, previous ACTIVE lab must be completed
    if lab_index > 0:
        prev_lab = level_labs[lab_index - 1]
        if prev_lab.id not in completed_ids:
            return False
    
    # If first in level, check if previous level's ACTIVE labs are all complete
    if lab_index == 0:
        level_index = next((i for i, l in enumerate(track_levels) if l.id == level.id), -1)
        if level_index > 0:
            prev_level = track_levels[level_index - 1]
            # Level 0 is an optional foundations level. It is available from
            # the start, but it must not gate the first graded level: adding a
            # foundations level ahead of an existing track would otherwise lock
            # every student who was already working through level 1.
            if prev_level.level_number == 0:
                return True
            # Only check active, visible labs in previous level
            prev_level_active_lab_ids = {
                l.id for l in prev_level.labs
                if l.is_active and (visible_lab_ids is None or l.id in visible_lab_ids)
            }
            if prev_level_active_lab_ids and not prev_level_active_lab_ids.issubset(completed_ids):
                return False
    
    return True


def should_reveal_target_ips(lab, session) -> bool:
    """Show target IPs for labs that opt in, and for VPN-only sessions.

    A VPN-only student reaches the lab over WireGuard, where Docker network
    aliases such as ``web.lab`` are not resolvable. Expose the computed target
    IPs for that session so the panel can show a hosts-file mapping. RangeBox
    sessions already resolve hostnames inside the desktop, so they keep the
    discovery flow unless the lab explicitly sets ``show_target_ips``.
    """
    if not session or not getattr(session, "network_subnet", None):
        return False
    return bool(
        getattr(lab, "show_target_ips", False)
        or not getattr(session, "rangebox_enabled", False)
    )


def get_current_lab(
    db: Session,
    user_id: int,
    track: Track,
    completed_ids: set,
    visible_lab_ids: Optional[set] = None,
) -> Optional[int]:
    """Get the ID of the next lab to complete in a track.

    ``visible_lab_ids`` mirrors :func:`is_lab_unlocked`: hidden labs are skipped
    so the "current lab" pointer never lands on something the student cannot
    open.
    """
    for level in sorted(track.levels, key=lambda l: l.level_number):
        for lab in sorted(level.labs, key=lab_order_key):
            if visible_lab_ids is not None and lab.id not in visible_lab_ids:
                continue
            if lab.id not in completed_ids:
                return lab.id
    return None


def get_accessible_exclusive_lab_ids(db: Session, user_id: int) -> set:
    """Get IDs of labs assigned to courses this user is enrolled in or instructs.

    Used for visibility checks on labs with visibility 'course' or 'pending_public',
    as well as legacy labs with is_course_exclusive=True.  The query is based purely
    on CourseLabAssignment + enrollment/ownership, so it works regardless of the
    visibility field on the lab itself.
    """
    now = datetime.now(timezone.utc)
    # Labs from courses the user is enrolled in
    enrolled_rows = db.query(CourseLabAssignment.lab_id).join(
        CourseEnrollment,
        CourseEnrollment.course_id == CourseLabAssignment.course_id,
    ).join(
        Course,
        Course.id == CourseLabAssignment.course_id,
    ).filter(
        CourseEnrollment.user_id == user_id,
        Course.end_date >= now,
        Course.is_active == True,
    ).all()
    # Labs from courses the user instructs
    instructed_rows = db.query(CourseLabAssignment.lab_id).join(
        Course,
        Course.id == CourseLabAssignment.course_id,
    ).filter(
        Course.instructor_id == user_id,
    ).all()
    from app.services.course_planning import cohort_lab_ids

    return (
        {r[0] for r in enrolled_rows}
        | {r[0] for r in instructed_rows}
        | cohort_lab_ids(db, user_id)
    )


def _is_lab_visible(
    lab,
    user,
    accessible_course_lab_ids: set,
    *,
    course_context: bool = False,
    lti_launch: bool = False,
) -> bool:
    """Check if a lab should be visible to the current user.

    When *course_context* is False (the default — main exercise list), labs with
    visibility 'course' are hidden so they only appear inside their course view.
    When *course_context* is True, course-visibility labs are shown if the user
    is enrolled in a course that assigned them.

    *lti_launch* is set only after a signed LTI launch grant has been verified
    for this user and lab. It lets the assigned exercise open even when the
    provisioned LTI user is not enrolled in the owning course. It does not
    override the inactive, draft, or minor/OSINT safety rules.

    Admins follow the same course-context rule: course-only labs stay out of
    the main exercise list for everyone. Admin management access is unaffected
    because the /admin/labs endpoints query Lab directly and never call this
    helper; admins still see inactive and draft labs here for testing.
    """
    vis = getattr(lab, 'visibility', 'public')
    if user.role == 'admin':
        if vis in ('course', 'pending_public') and not course_context:
            return False
        return True
    if not lab.is_active:
        return False
    # Fictional OSINT scenarios can involve public-profile, phone, or live-site
    # material that is not appropriate as a default for a learner who has
    # declared themselves under 18. The Beginning Cybersecurity pathway keeps its own
    # local, synthetic exercises; the OSINT track remains available to adults
    # and to instructor-assigned courses.
    if getattr(user, "is_minor", False) and getattr(lab, "category", "") == "osint":
        return False
    if vis == 'public':
        return True
    if vis == 'draft':
        return getattr(lab, 'created_by', None) == user.id
    if vis in ('course', 'pending_public'):
        if lti_launch:
            return True
        # In the main exercise list, hide course-only labs entirely
        if not course_context:
            return False
        if getattr(lab, 'created_by', None) == user.id:
            return True
        return lab.id in accessible_course_lab_ids
    return False


def lab_unlocked_for_user(db: Session, user, lab: Lab) -> bool:
    """Whether ``user`` may open ``lab`` under the sequential-track rules.

    Mirrors the lock enforced by ``get_lab_details`` so spawn/launch cannot
    start an environment for a lab the student is not allowed to open. Keeping
    the two paths in one helper prevents them from drifting again.
    """
    if user.is_admin or getattr(user, "is_instructor", False):
        return True
    from app.services.course_planning import cohort_lab_ids

    if lab.id in cohort_lab_ids(db, user.id):
        return True
    if not lab.level_id:
        return True

    completed_ids = get_user_completions(db, user.id)
    visible_lab_ids = _visible_lab_ids(
        lab.level.track,
        user,
        get_accessible_exclusive_lab_ids(db, user.id),
    )
    return is_lab_unlocked(
        db,
        user.id,
        lab,
        completed_ids,
        getattr(user, "is_instructor", False),
        visible_lab_ids,
    )


def _visible_lab_ids(track: Track, user, accessible_course_lab_ids: set) -> set:
    """IDs of the labs *user* can see anywhere in *track*.

    Sequential unlocking and the "current lab" pointer must only count labs a
    student can actually open. A hidden draft or course-only lab in the chain
    is uncompletable, so counting it would lock every lab that follows it.
    """
    return {
        lab.id
        for level in track.levels
        for lab in level.labs
        if _is_lab_visible(lab, user, accessible_course_lab_ids)
    }


def check_rate_limit(db: Session, user_id: int, lab_id: int) -> bool:
    """Check if user is rate limited for flag submissions"""
    one_minute_ago = datetime.now(timezone.utc) - timedelta(minutes=1)
    
    recent_attempts = db.query(func.count(FlagAttempt.id)).filter(
        FlagAttempt.user_id == user_id,
        FlagAttempt.lab_id == lab_id,
        FlagAttempt.attempted_at >= one_minute_ago
    ).scalar()
    
    return recent_attempts >= 10


def _expected_flag_hash(
    db: Session,
    user_id: int,
    lab_id: int,
    db_flag_hash: Optional[str],
) -> Optional[str]:
    """Return the newest session's seeded hash, or the shared lab hash.

    Reading the newest row even when its seeded hash is NULL prevents a stale
    seeded session from grading a newer session that fell back to the shared
    lab flag.
    """
    latest_session = (
        db.query(LabSession.seeded_flag_hash)
        .filter(
            LabSession.user_id == user_id,
            LabSession.lab_id == lab_id,
        )
        .order_by(LabSession.started_at.desc())
        .first()
    )
    return latest_session[0] if latest_session and latest_session[0] else db_flag_hash


def _wrong_flag_hint(submitted_flag: str, expected_hash: Optional[str]) -> str:
    """Build a format/case hint for an incorrect flag without leaking the answer.

    Hashes a few common mangles of the submission (case slips, missing OCR{...}
    wrapper, stray quotes, look-alike digits/letters) against the expected hash
    so the hint can point at the exact mistake. When none of the mangles match,
    a generic format reminder comes back instead. Only the submitted string is
    ever echoed or transformed; the correct flag never leaves the server.
    """
    generic = (
        "Flags are case-sensitive and must match exactly. Check the format "
        "shown in the workbook, usually OCR{...}, with no extra spaces or quotes."
    )
    lookalike = (
        "Check digits and look-alike characters. Flags often use 0 for o, 1 for "
        "l or i, 3 for e, 5 for s, and 7 for t. Copy the flag from the desktop "
        "instead of retyping it when possible."
    )
    if not expected_hash:
        return generic

    def _matches(candidate: str) -> bool:
        cand_hash = hashlib.sha256(candidate.encode()).hexdigest()
        return hmac.compare_digest(cand_hash, expected_hash)

    if _matches(submitted_flag.lower()) or _matches(submitted_flag.upper()):
        return "Check the letter case; flags are case-sensitive."
    if not (submitted_flag.startswith("OCR{") and submitted_flag.endswith("}")):
        if _matches("OCR{" + submitted_flag + "}"):
            return "Submit the complete flag, including the OCR{...} wrapper."
    unquoted = submitted_flag.strip("\"'")
    if unquoted != submitted_flag and _matches(unquoted):
        return "Drop the surrounding quotes and submit the bare flag."

    # Leetspeak is the most common manual-submission mistake: a learner reads
    # "1" as "l" or "i" (or the reverse) when copying from the workbook. Try a
    # bounded set of one- and two-character substitutions and point at the
    # ambiguity without revealing the answer.
    confusables = {
        "0": "o", "o": "0",
        "1": "l", "l": "1",
        "i": "1", "3": "e", "e": "3",
        "5": "s", "s": "5",
        "7": "t", "t": "7",
    }
    seen = {submitted_flag}
    frontier = [submitted_flag]
    for _depth in range(2):
        next_frontier = []
        for variant in frontier:
            for index, char in enumerate(variant):
                replacement = confusables.get(char.lower())
                if not replacement:
                    continue
                candidate = (
                    variant[:index]
                    + (replacement.upper() if char.isupper() else replacement)
                    + variant[index + 1:]
                )
                if candidate in seen:
                    continue
                if _matches(candidate):
                    return lookalike
                seen.add(candidate)
                next_frontier.append(candidate)
                if len(seen) >= 96:
                    break
            if len(seen) >= 96:
                break
        frontier = next_frontier
        if len(seen) >= 96:
            break

    return generic


# ==================== Track Endpoints ====================

@router.get("/workbooks")
def list_workbooks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Workbook landing data: every shipped track that has a workbook, with the
    URL of its workbook root. Derived from lab.workbook fields, so it reflects
    exactly what this install ships (edition-correct with no extra config)."""
    from sqlalchemy import text
    # Per (track, wiki-root) counts. A track can span more than one wiki root
    # (e.g. a few leftover labs pointing at a renamed course wiki); pick the
    # root the most labs use so the tile links to the track's real workbook.
    rows = db.execute(text(
        "SELECT t.id, t.name, t.slug, t.sort_order, "
        "  (regexp_match(l.workbook, '^(wiki/(range|course)/[^/]+)/'))[1] AS root, "
        "  count(*) AS n "
        "FROM tracks t "
        "JOIN levels lv ON lv.track_id = t.id "
        "JOIN labs l ON l.level_id = lv.id "
        "WHERE l.workbook LIKE 'wiki/%' "
        "GROUP BY t.id, t.name, t.slug, t.sort_order, root"
    )).fetchall()

    by_track = {}
    for tid, name, slug, sort_order, root, n in rows:
        if not root:
            continue
        e = by_track.setdefault(tid, {
            "id": tid, "name": name, "slug": slug,
            "sort_order": sort_order if sort_order is not None else 10**9,
            "roots": {}, "total": 0,
        })
        e["roots"][root] = e["roots"].get(root, 0) + int(n)
        e["total"] += int(n)

    # Where each card should open: the workbook page for the exercise the
    # learner is currently on in that track, or the first exercise when they
    # have not started. A running session wins over the sequential pointer so
    # the card returns to the desktop the learner actually has open.
    completed_ids = get_user_completions(db, current_user.id)
    accessible_course_lab_ids = get_accessible_exclusive_lab_ids(db, current_user.id)
    track_ids = list(by_track)
    tracks = (
        db.query(Track)
        .options(joinedload(Track.levels).joinedload(Level.labs))
        .filter(Track.id.in_(track_ids))
        .all()
    ) if track_ids else []
    tracks_by_id = {track.id: track for track in tracks}

    running_by_track = {}
    if track_ids:
        running_rows = (
            db.query(LabSession.lab_id, Level.track_id)
            .join(Lab, Lab.id == LabSession.lab_id)
            .join(Level, Level.id == Lab.level_id)
            .filter(
                LabSession.user_id == current_user.id,
                LabSession.status.in_(["running", "starting"]),
            )
            .order_by(LabSession.started_at.desc())
            .all()
        )
        for lab_id, track_id in running_rows:
            running_by_track.setdefault(track_id, lab_id)

    out = []
    for e in sorted(by_track.values(), key=lambda x: (x["sort_order"], x["name"])):
        if not e["roots"]:
            continue
        best = max(e["roots"].items(), key=lambda kv: kv[1])[0]
        track = tracks_by_id.get(e["id"])
        start_url = "/" + best + "/"
        start_label = ""
        started = False

        if track is not None:
            visible_labs = [
                lab
                for level in sorted(track.levels, key=lambda l: l.level_number)
                for lab in sorted(level.labs, key=lab_order_key)
                if _is_lab_visible(lab, current_user, accessible_course_lab_ids)
            ]
            lab_choices = {lab.id: lab for lab in visible_labs}
            started = any(lab.id in completed_ids for lab in visible_labs)
            current_lab_id = running_by_track.get(track.id)
            if current_lab_id is not None:
                started = True
            if current_lab_id not in lab_choices:
                current_lab_id = get_current_lab(
                    db,
                    current_user.id,
                    track,
                    completed_ids,
                    {lab.id for lab in visible_labs},
                )
            current_lab = lab_choices.get(current_lab_id)
            if current_lab is None and visible_labs:
                # Every exercise is complete: return to the last one so the
                # card still lands on a real workbook page.
                current_lab = visible_labs[-1]
            if current_lab is not None and current_lab.workbook:
                start_url = "/" + current_lab.workbook.lstrip("/")
                start_label = current_lab.name
            elif visible_labs:
                fallback = next(
                    (lab for lab in visible_labs if lab.workbook), None
                )
                if fallback is not None:
                    start_url = "/" + fallback.workbook.lstrip("/")
                    start_label = fallback.name

        out.append({
            "id": e["id"],
            "name": e["name"],
            "slug": e["slug"],
            "url": "/" + best + "/",
            "start_url": start_url,
            "start_label": start_label,
            "started": started,
            "type": "course" if "/course/" in best else "range",
            "exercises": e["total"],
        })
    return {"workbooks": out}


@router.get("/tracks")
def list_tracks(
    role: str | None = Query(
        None,
        max_length=64,
        description="Optional career-pathway id. Narrows the response to that pathway's visible tracks.",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all tracks with user progress.

    ``role`` is an optional career-pathway filter. The router intersects the
    pathway's track list with the tracks already visible to this learner, so
    the filter can only narrow the response, never expand access.
    """
    tracks = db.query(Track).filter(Track.is_active == True).order_by(Track.sort_order).all()
    completed_ids = get_user_completions(db, current_user.id)
    accessible_course_lab_ids = get_accessible_exclusive_lab_ids(db, current_user.id)

    result = []
    for track in tracks:
        # Group visible labs by level once. The card needs the same set for the
        # total, the current level, and the difficulty, so re-filtering three
        # times is both slower and easier to get inconsistent.
        visible_by_level = []
        for level in sorted(track.levels, key=lambda l: l.level_number):
            level_labs = [
                lab for lab in level.labs
                if _is_lab_visible(lab, current_user, accessible_course_lab_ids)
            ]
            if level_labs:
                visible_by_level.append((level, level_labs))

        total_labs = sum(len(level_labs) for _, level_labs in visible_by_level)

        # Hide tracks where no labs are visible to this user
        if total_labs == 0:
            continue

        visible_labs = [
            lab for _, level_labs in visible_by_level for lab in level_labs
        ]
        completed_labs = sum(1 for lab in visible_labs if lab.id in completed_ids)

        # Find the current level. Level 0 is a real level (Network
        # Foundations), so it must not be treated as "no level".
        current_level = None
        current_level_name = None
        for level, level_labs in visible_by_level:
            level_lab_ids = {lab.id for lab in level_labs}
            if not level_lab_ids.issubset(completed_ids):
                current_level = level.level_number
                current_level_name = level.name
                break

        if completed_labs == total_labs:
            level_label = "Complete"
        elif current_level is None:
            level_label = "Not started"
        elif current_level == 0:
            level_label = current_level_name or "Foundations"
        else:
            level_label = f"Level {current_level}"

        difficulty, difficulty_rank = aggregate_difficulty(
            lab.difficulty for lab in visible_labs
        )

        result.append({
            "id": track.id,
            "name": track.name,
            "slug": track.slug,
            "description": track.description,
            "icon": track.icon,
            "color": track.color,
            "total_labs": total_labs,
            "completed_labs": completed_labs,
            "current_level": current_level,
            "current_level_name": current_level_name,
            "level_label": level_label,
            "level_count": len(visible_by_level),
            "start_level": visible_by_level[0][0].level_number,
            "difficulty": difficulty,
            "difficulty_rank": difficulty_rank,
            "sort_order": track.sort_order or 0,
            "progress_percent": round(completed_labs / total_labs * 100) if total_labs > 0 else 0,
            "is_complete": completed_labs == total_labs and total_labs > 0
        })

    # Beginner-first ordering keeps the learner's first screen approachable.
    # Staff keep their explicit sort_order so the drag-to-reorder tool still
    # does what it says.
    if current_user.role not in ("admin", "instructor"):
        result.sort(key=lambda item: (
            item["difficulty_rank"], item["sort_order"], item["name"].lower()
        ))

    # Count what this learner can actually see before narrowing to the chosen
    # pathway. The client uses the count for "X of Y" without fetching all rows.
    total_tracks = len(result)
    if role:
        wanted = set(role_track_slugs(role))
        result = [item for item in result if item["slug"] in wanted]

    return {"tracks": result, "total_tracks": total_tracks}


def _certificate_achievements(
    db: Session,
    user_id: int,
    level_lab_ids: set,
) -> List[dict]:
    """Achievements earned for this certificate's exercises and contexts.

    Achievements are course- or competition-scoped, while a certificate is
    level-scoped. A certificate therefore shows:

    * per-exercise awards whose ``lab_id`` is one of this level's exercises;
    * course-level awards from a course that teaches this level (for example a
      Clean Sweep or admin-defined course badge);
    * competition awards from an event whose exercise set includes this level.

    Awards from other exercises in the same course, unrelated courses, or
    competitions that never use this level are deliberately excluded. Without
    the lab filter, a course with several levels leaked every badge from every
    level onto each level's certificate.
    """
    if not level_lab_ids:
        return []

    course_rows = db.query(CourseLabAssignment.course_id).join(
        CourseEnrollment,
        CourseEnrollment.course_id == CourseLabAssignment.course_id,
    ).filter(
        CourseEnrollment.user_id == user_id,
        CourseLabAssignment.lab_id.in_(level_lab_ids),
    ).distinct().all()
    course_ids = {row[0] for row in course_rows}

    rows = []
    if course_ids:
        rows = db.query(Achievement).options(
            joinedload(Achievement.course)
        ).filter(
            Achievement.user_id == user_id,
            Achievement.course_id.in_(course_ids),
            or_(
                Achievement.lab_id.is_(None),
                Achievement.lab_id.in_(level_lab_ids),
            ),
        ).order_by(Achievement.awarded_at.asc(), Achievement.id.asc()).all()

    # Competition awards have no course_id. Include an event only when its lab
    # set includes at least one exercise from this level, so an unrelated event
    # cannot decorate the certificate.
    competition_ids = {
        row[0] for row in db.query(CompetitionLab.competition_id).filter(
            CompetitionLab.lab_id.in_(level_lab_ids)
        ).all()
    }
    if competition_ids:
        competition_rows = db.query(Achievement).filter(
            Achievement.user_id == user_id,
            Achievement.achievement_type.like("comp_%"),
        ).order_by(Achievement.awarded_at.asc(), Achievement.id.asc()).all()
        for row in competition_rows:
            parts = competition_achievement_parts(row.achievement_type)
            if parts and parts[0] in competition_ids:
                rows.append(row)

    rows.sort(key=lambda row: (row.awarded_at or datetime.min, row.id or 0))

    grouped: dict[str, dict] = {}
    for row in rows:
        entry = grouped.setdefault(row.achievement_type, {
            "type": row.achievement_type,
            "label": resolve_achievement_label(db, row.achievement_type),
            "icon": resolve_achievement_icon(db, row.achievement_type),
            "count": 0,
            "courses": [],
            "first_awarded": row.awarded_at,
        })
        entry["count"] += 1
        course_name = row.course.name if row.course else None
        if course_name and course_name not in entry["courses"]:
            entry["courses"].append(course_name)

    ordered = sorted(
        grouped.values(),
        key=lambda item: (
            item["first_awarded"] or datetime.min,
            item["label"].lower(),
        ),
    )
    # The profile summary serializes certificates with JSONResponse, so keep
    # every value JSON-safe. The certificate endpoint can still use the ISO
    # timestamp if a client wants to display it.
    for item in ordered:
        item["first_awarded"] = (
            item["first_awarded"].isoformat() if item["first_awarded"] else None
        )
    return ordered


CERTIFICATE_DESIGNS = {"classic", "executive", "modern", "minimal"}


def _certificate_design(db: Session) -> str:
    """Return the configured certificate design, falling back to classic."""
    value = (
        settings_service.get_setting(db, "certificate_design", "classic") or "classic"
    ).strip().lower()
    return value if value in CERTIFICATE_DESIGNS else "classic"


def build_level_certificate(
    db: Session,
    current_user: User,
    track: Track,
    level: Level,
    visible_labs: List[Lab],
    completed_ids: set,
    *,
    include_qr: bool = True,
    include_achievements: bool = True,
    base_url: Optional[str] = None,
    design: Optional[str] = None,
) -> Optional[dict]:
    """Build the certificate payload for one level, or None when incomplete.

    Shared by the single-certificate endpoint and the profile transcript so the
    two views can never disagree about when a certificate exists or what its
    deterministic ID is.
    """
    required_labs = [
        lab for lab in visible_labs
        if getattr(lab, "counts_toward_certificate", True)
    ]
    completed_required = [lab for lab in required_labs if lab.id in completed_ids]
    if not required_labs or len(completed_required) < len(required_labs):
        return None

    completion_rows = db.query(LabCompletion.completed_at).filter(
        LabCompletion.user_id == current_user.id,
        LabCompletion.lab_id.in_([lab.id for lab in required_labs]),
        LabCompletion.flag_submitted.isnot(None),
        LabCompletion.flag_submitted != "",
    ).all()
    completion_dates = [row[0] for row in completion_rows if row[0] is not None]
    issued_at = max(completion_dates) if completion_dates else datetime.now(timezone.utc)

    # Best quiz score for this level (if a quiz exists and was attempted)
    quiz_score = None
    quiz_passed = None
    try:
        from app.models import LevelQuiz, QuizAttempt
        quiz = db.query(LevelQuiz).filter(LevelQuiz.level_id == level.id, LevelQuiz.is_active == True).first()
        if quiz:
            best = db.query(QuizAttempt).filter(
                QuizAttempt.user_id == current_user.id,
                QuizAttempt.quiz_id == quiz.id,
            ).order_by(QuizAttempt.score.desc()).first()
            if best:
                quiz_score = best.score
                quiz_passed = best.passed
    except Exception:
        pass

    digest = hashlib.sha256(
        f"{current_user.id}:{track.slug}:{level.id}".encode()
    ).hexdigest()[:10].upper()
    certificate_id = (
        f"OCR-{_CERTIFICATE_TRACK_CODES.get(track.slug, track.slug.upper()[:8])}"
        f"-L{level.level_number:02d}-{digest}"
    )

    # Verification URL. Prefer an explicit request-derived base, then the
    # certificate_verify_url setting, then the platform's public host.
    configured_base = (
        settings_service.get_setting(db, "certificate_verify_url", "") or ""
    ).rstrip("/")
    base_url = (base_url or configured_base).rstrip("/")
    if not base_url:
        public_host = (getattr(settings, "SERVER_PUBLIC_HOST", "") or "").strip()
        if public_host and public_host not in ("localhost", "127.0.0.1"):
            if not public_host.startswith(("http://", "https://")):
                public_host = f"https://{public_host}"
            base_url = public_host.rstrip("/")
    verify_path = f"/verify/certificate/{certificate_id}"
    verify_url = (base_url + verify_path) if base_url else verify_path
    public_verification = bool(
        getattr(current_user, "certificates_public", False)
    )
    if not public_verification:
        verify_url = None

    # Generate QR code (base64 PNG) for the verify URL.
    qr_code = None
    if include_qr and public_verification:
        try:
            import base64 as _b64
            import io

            import qrcode

            img = qrcode.make(verify_url if verify_url.startswith("http") else f"http://localhost{verify_url}")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            qr_code = "data:image/png;base64," + _b64.b64encode(buf.getvalue()).decode()
        except Exception as e:
            logger.warning(f"QR generation failed: {e}")

    return {
        "certificate_id": certificate_id,
        "design": (
            design.strip().lower()
            if design and design.strip().lower() in CERTIFICATE_DESIGNS
            else _certificate_design(db)
        ),
        # Prefer the name the student supplied in their profile; fall back to
        # the login handle so a half-filled profile still prints something.
        "recipient": current_user.display_name,
        "track_name": track.name,
        "track_slug": track.slug,
        "track_color": track.color,
        "level_id": level.id,
        "level_number": level.level_number,
        "level_name": level.name,
        "level_description": level.description,
        "exercises_completed": len(completed_required),
        "exercises_total": len(required_labs),
        "quiz_score": quiz_score,
        "quiz_passed": quiz_passed,
        "issued_on": issued_at.date().isoformat(),
        "issued_display": issued_at.strftime("%d %B %Y"),
        "issuer": "SWOCTS",
        "verify_url": verify_url,
        "public_verification": public_verification,
        "qr_code": qr_code,
        "achievements": (
            _certificate_achievements(
                db, current_user.id, {lab.id for lab in visible_labs}
            )
            if include_achievements else []
        ),
    }


def _certificate_base_url(request: Request, db: Session) -> str:
    """Absolute base for certificate QR links behind the reverse proxy."""
    configured = (
        settings_service.get_setting(db, "certificate_verify_url", "") or ""
    ).rstrip("/")
    if configured:
        return configured
    proto = request.headers.get("x-forwarded-proto") or request.url.scheme
    host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    if host:
        return f"{proto}://{host}".rstrip("/")
    public_host = (getattr(settings, "SERVER_PUBLIC_HOST", "") or "").strip()
    if public_host:
        if not public_host.startswith(("http://", "https://")):
            public_host = f"https://{public_host}"
        return public_host.rstrip("/")
    return ""


PDF_CERTIFICATE_THEMES = {
    "classic": {
        "paper": (255, 253, 248),
        "accent": (176, 141, 60),
        "heading": (31, 41, 55),
        "detail": (75, 85, 99),
        "muted": (107, 114, 128),
        "name": (17, 24, 39),
        "name_rule": (216, 192, 138),
        "name_rule_width": 0.3,
        "frame_rule": (216, 192, 138),
        "title_font": ("Times", "B", 30),
        "name_font": ("Times", "B", 30),
        "align": "C",
        "x": 20.0,
        "w": 257.0,
    },
    "executive": {
        "paper": (255, 255, 255),
        "accent": (200, 162, 74),
        "heading": (11, 37, 69),
        "detail": (11, 37, 69),
        "muted": (71, 85, 105),
        "name": (11, 37, 69),
        "name_rule": (200, 162, 74),
        "name_rule_width": 0.8,
        "frame_rule": (215, 222, 232),
        "title_font": ("Times", "B", 28),
        "name_font": ("Times", "B", 30),
        "align": "L",
        "x": 30.0,
        "w": 237.0,
    },
    "modern": {
        "paper": (255, 255, 255),
        "accent": (15, 118, 110),
        "heading": (15, 23, 42),
        "detail": (15, 118, 110),
        "muted": (71, 85, 105),
        "name": (15, 23, 42),
        "name_rule": (15, 118, 110),
        "name_rule_width": 1.2,
        "frame_rule": (226, 232, 240),
        "title_font": ("Helvetica", "B", 26),
        "name_font": ("Helvetica", "B", 28),
        "align": "L",
        "x": 30.0,
        "w": 237.0,
    },
    "minimal": {
        "paper": (255, 255, 255),
        "accent": (107, 114, 128),
        "heading": (17, 24, 39),
        "detail": (107, 114, 128),
        "muted": (107, 114, 128),
        "name": (17, 24, 39),
        "name_rule": (209, 213, 219),
        "name_rule_width": 0.4,
        "frame_rule": (209, 213, 219),
        "title_font": ("Helvetica", "", 26),
        "name_font": ("Helvetica", "B", 28),
        "align": "C",
        "x": 20.0,
        "w": 257.0,
    },
}


def _certificate_pdf_bytes(certificate: dict) -> bytes:
    """Render the certificate as a clean, shareable landscape A4 PDF.

    The web page remains the primary view; this file is for LinkedIn posts,
    e-portfolios, and printing where a consistent asset is better than a
    browser print dialog. Each web design has a matching PDF treatment so a
    download never silently falls back to the classic layout.
    """
    import base64
    import os
    import tempfile

    from fpdf import FPDF

    design = str(certificate.get("design") or "classic").strip().lower()
    if design not in CERTIFICATE_DESIGNS:
        design = "classic"

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_title("SWOCTS Cyber Range certificate")
    pdf.set_author("SWOCTS Cyber Range")
    pdf.set_subject("Certificate of completion")
    pdf.set_creator("SWOCTS Cyber Range")
    pdf.set_keywords("SWOCTS, cyber range, certificate, accessibility")
    apply_pdf_metadata(
        pdf,
        "SWOCTS Cyber Range certificate",
        "Certificate of completion",
    )
    if hasattr(pdf, "set_lang"):
        pdf.set_lang("en")
    pdf.add_page()
    pdf.set_auto_page_break(False)

    qr_path = None
    qr_code = certificate.get("qr_code")
    if qr_code:
        try:
            encoded = qr_code.split(",", 1)[1] if "," in qr_code else qr_code
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as handle:
                handle.write(base64.b64decode(encoded))
                qr_path = handle.name
        except Exception as exc:  # pragma: no cover - QR is decorative
            logger.warning("Certificate PDF QR render failed: %s", exc)
            qr_path = None

    try:
        _draw_certificate_pdf(pdf, certificate, design, qr_path)
    finally:
        if qr_path:
            try:
                os.unlink(qr_path)
            except OSError:
                pass

    return bytes(pdf.output())


def _draw_certificate_pdf(pdf, certificate: dict, design: str, qr_path: str | None) -> None:
    """Draw one certificate design onto an FPDF page."""
    theme = PDF_CERTIFICATE_THEMES[design]
    accent = theme["accent"]
    heading = theme["heading"]
    muted = theme["muted"]
    align = theme["align"]
    x = theme["x"]
    w = theme["w"]

    pdf.set_fill_color(*theme["paper"])
    pdf.rect(0, 0, 297, 210, style="F")

    if design == "classic":
        pdf.set_draw_color(*accent)
        pdf.set_line_width(1.2)
        pdf.rect(8, 8, 281, 194)
        pdf.set_line_width(0.3)
        pdf.set_draw_color(216, 192, 138)
        pdf.rect(12, 12, 273, 186)
    elif design == "executive":
        pdf.set_draw_color(*accent)
        pdf.set_line_width(2.0)
        pdf.rect(7, 7, 283, 196)
        pdf.set_draw_color(*heading)
        pdf.set_line_width(0.8)
        pdf.rect(12, 12, 273, 186)
    elif design == "modern":
        pdf.set_draw_color(226, 232, 240)
        pdf.set_line_width(0.4)
        pdf.rect(8, 8, 281, 194)
        pdf.set_fill_color(*accent)
        pdf.rect(8, 8, 6, 194, style="F")
    else:  # minimal
        pdf.set_draw_color(209, 213, 219)
        pdf.set_line_width(0.4)
        pdf.rect(14, 14, 269, 182)

    if design == "classic":
        pdf.set_text_color(*accent)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(0, 22)
        pdf.cell(297, 6, "SWOCTS CYBER RANGE", align="C")

        pdf.set_text_color(*heading)
        pdf.set_font(*theme["title_font"])
        pdf.set_xy(0, 31)
        pdf.cell(297, 14, "Certificate of Completion", align="C")

        pdf.set_draw_color(*accent)
        pdf.set_line_width(0.6)
        pdf.line(110, 49, 187, 49)
    elif design == "executive":
        pdf.set_text_color(*heading)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(x, 22)
        pdf.cell(w, 6, "SWOCTS CYBER RANGE")

        pdf.set_font(*theme["title_font"])
        pdf.set_xy(x, 29)
        pdf.cell(w, 14, "Certificate of Completion")

        pdf.set_draw_color(*heading)
        pdf.set_line_width(1.0)
        pdf.line(x, 47, x + w, 47)
    elif design == "modern":
        pdf.set_text_color(*accent)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(x, 21)
        pdf.cell(w, 6, "SWOCTS CYBER RANGE", align="R")

        pdf.set_text_color(*heading)
        pdf.set_font(*theme["title_font"])
        pdf.set_xy(x, 29)
        pdf.cell(w, 14, "Certificate of Completion")

        pdf.set_draw_color(*accent)
        pdf.set_line_width(1.2)
        pdf.line(x, 47, x + 40, 47)
    else:  # minimal
        pdf.set_text_color(*muted)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_xy(0, 23)
        pdf.cell(297, 6, "SWOCTS CYBER RANGE", align="C")

        pdf.set_text_color(*heading)
        pdf.set_font(*theme["title_font"])
        pdf.set_xy(0, 31)
        pdf.cell(297, 14, "Certificate of Completion", align="C")

        pdf.set_draw_color(*theme["frame_rule"])
        pdf.set_line_width(0.3)
        pdf.line(128.5, 48, 168.5, 48)

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(*muted)
    pdf.set_xy(x, 57)
    pdf.cell(w, 7, "This is to certify that", align=align)

    recipient = str(certificate.get("recipient") or "Learner")
    pdf.set_font(*theme["name_font"])
    pdf.set_text_color(*theme["name"])
    pdf.set_xy(x, 66)
    pdf.cell(w, 15, recipient, align=align)
    name_width = min(max(60.0, pdf.get_string_width(recipient) + 24), w)
    line_x = 148.5 - name_width / 2 if align == "C" else x
    pdf.set_draw_color(*theme["name_rule"])
    pdf.set_line_width(theme["name_rule_width"])
    pdf.line(line_x, 83, line_x + name_width, 83)

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(*muted)
    pdf.set_xy(x, 89)
    pdf.cell(w, 7, "has successfully completed", align=align)

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*heading)
    pdf.set_xy(x, 98)
    pdf.cell(
        w, 9,
        f"Level {certificate['level_number']}: {certificate['level_name']}",
        align=align,
    )

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*theme["detail"])
    pdf.set_xy(x, 108)
    pdf.cell(w, 7, str(certificate.get("track_name") or ""), align=align)

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*accent)
    pdf.set_xy(x, 116)
    pdf.cell(
        w, 6,
        f"{certificate['exercises_completed']} of {certificate['exercises_total']} exercises completed",
        align=align,
    )

    achievements = certificate.get("achievements") or []
    if achievements:
        labels = []
        for item in achievements[:8]:
            label = str(item.get("label") or "")
            count = item.get("count") or 1
            if label:
                labels.append(f"{label}{(f' x{count}' if count > 1 else '')}")
        if labels:
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(*muted)
            pdf.set_xy(x, 128)
            pdf.multi_cell(w, 4, "Achievements: " + "  -  ".join(labels), align=align)

    pdf.set_draw_color(*theme["frame_rule"])
    pdf.set_line_width(0.4)
    pdf.line(x, 158, x + w, 158)

    meta_x = x if align == "L" else 24.0
    id_x = x + 96 if align == "L" else 120.0

    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(*muted)
    pdf.set_xy(meta_x, 164)
    pdf.cell(70, 4, "DATE AWARDED")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*heading)
    pdf.set_xy(meta_x, 169)
    pdf.cell(90, 5, str(certificate.get("issued_display") or ""))

    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(*muted)
    pdf.set_xy(id_x, 164)
    pdf.cell(70, 4, "CERTIFICATE ID")
    pdf.set_font("Courier", "", 9)
    pdf.set_text_color(*heading)
    pdf.set_xy(id_x, 169)
    pdf.cell(95, 5, str(certificate.get("certificate_id") or ""))

    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(*muted)
    pdf.set_xy(meta_x, 178)
    pdf.cell(
        70, 4,
        "VERIFY" if certificate.get("public_verification", True) else "PUBLIC VERIFICATION",
    )
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(*accent)
    pdf.set_xy(meta_x, 182)
    pdf.cell(
        205,
        5,
        str(certificate.get("verify_url") or "Off by account holder"),
    )

    if qr_path:
        pdf.image(qr_path, x=252, y=160, w=26)


def _load_level_certificate(
    request: Request,
    track_slug: str,
    level_id: int,
    include_achievements: bool,
    db: Session,
    current_user: User,
    design: Optional[str] = None,
) -> dict:
    """Resolve the track/level and return the certificate payload or raise."""
    track = db.query(Track).options(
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
    ).filter(
        Track.slug == track_slug,
        Track.is_active == True,
    ).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    level = next((lv for lv in track.levels if lv.id == level_id), None)
    if not level:
        raise HTTPException(status_code=404, detail="Level not found")

    accessible_course_lab_ids = get_accessible_exclusive_lab_ids(db, current_user.id)
    visible_labs = [
        lab for lab in level.labs
        if _is_lab_visible(lab, current_user, accessible_course_lab_ids)
    ]
    if not visible_labs:
        raise HTTPException(
            status_code=400,
            detail="This level has no exercises available to you.",
        )

    completed_ids = get_user_completions(db, current_user.id)
    certificate = build_level_certificate(
        db, current_user, track, level, visible_labs, completed_ids,
        include_achievements=include_achievements,
        base_url=_certificate_base_url(request, db),
        design=design,
    )
    if certificate is None:
        raise HTTPException(
            status_code=403,
            detail=(
                "Complete every exercise in this level before requesting a "
                "certificate."
            ),
        )
    return certificate


@router.get(
    "/tracks/{track_slug}/levels/{level_id}/certificate",
    summary="Get a printable level-completion certificate",
    response_description="Certificate metadata for a completed level",
)
def get_level_certificate(
    request: Request,
    track_slug: str,
    level_id: int,
    include_achievements: bool = Query(
        True,
        description="Include achievements earned in courses that contain this level's labs",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the data needed to render a printable certificate.

    A certificate is only issued when every lab the student can see in the
    level has been completed. The certificate ID is deterministic for a
    (user, track, level) triple so the same certificate can be reissued without
    changing its identifier.
    """
    return _load_level_certificate(
        request, track_slug, level_id, include_achievements, db, current_user
    )


@router.get(
    "/tracks/{track_slug}/levels/{level_id}/certificate.pdf",
    summary="Download the certificate as a PDF",
    response_class=Response,
)
def get_level_certificate_pdf(
    request: Request,
    track_slug: str,
    level_id: int,
    include_achievements: bool = Query(True),
    design: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    certificate = _load_level_certificate(
        request, track_slug, level_id, include_achievements, db, current_user,
        design=design,
    )
    pdf_bytes = _certificate_pdf_bytes(certificate)
    filename = f"{certificate['certificate_id']}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/verify/certificate/{certificate_id}")
@limiter.limit("30/minute")
def verify_certificate(
    request: Request,
    certificate_id: str,
    db: Session = Depends(get_db),
):
    """Public verification endpoint for a certificate ID.

    Certificates are derived from completion records, so this resolves the
    deterministic ID back to the matching user/level and re-checks that the
    level is still complete. Only public certificate fields are returned; no
    username, email, or account details are exposed.
    """
    # Public certificate lookup is intentionally global: a verifier may hold a
    # certificate from any institution. It returns only public certificate
    # fields and never exposes account details.
    from app.services.security_events import set_rls_context

    set_rls_context(db, institution_id=None, system_admin=True)
    if certificate_id.upper().startswith("OCR-EVT-"):
        return verify_event_certificate(
            db,
            certificate_id,
            base_url=_certificate_base_url(request, db),
        )

    m = parse_certificate_id(certificate_id)
    if not m:
        raise HTTPException(status_code=400, detail="Invalid certificate ID format")

    track_prefix = m.group(1).upper()
    level_number = int(m.group(2))
    digest = m.group(3)
    invalid = {
        "valid": False,
        "certificate_id": certificate_id,
        "reason": "Certificate not found or no longer valid.",
    }

    tracks = [
        track for track in db.query(Track).filter(Track.is_active == True).all()
        if _CERTIFICATE_TRACK_CODES.get(track.slug, track.slug.upper()[:8]) == track_prefix
    ]
    if not tracks:
        return invalid

    for track in tracks:
        level = next(
            (lv for lv in track.levels if lv.level_number == level_number),
            None,
        )
        if not level:
            continue

        lab_ids = [lab.id for lab in level.labs if lab.is_active]
        if not lab_ids:
            continue

        candidate_ids = {
            row[0] for row in db.query(LabCompletion.user_id).filter(
                LabCompletion.lab_id.in_(lab_ids),
                LabCompletion.flag_submitted.isnot(None),
                LabCompletion.flag_submitted != "",
            ).distinct().all()
        }
        for user_id in candidate_ids:
            expected = hashlib.sha256(
                f"{user_id}:{track.slug}:{level.id}".encode()
            ).hexdigest()[:10].upper()
            if expected != digest:
                continue

            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                continue
            if not getattr(user, "certificates_public", False):
                return invalid

            accessible = get_accessible_exclusive_lab_ids(db, user_id)
            visible_labs = [
                lab for lab in level.labs
                if lab.is_active and _is_lab_visible(lab, user, accessible)
            ]
            completed_ids = get_user_completions(db, user_id)
            certificate = build_level_certificate(
                db, user, track, level, visible_labs, completed_ids,
                include_qr=False,
                include_achievements=False,
                base_url=_certificate_base_url(request, db),
            )
            if not certificate:
                return invalid

            return {
                "valid": True,
                "certificate_id": certificate["certificate_id"],
                "recipient": certificate["recipient"],
                "track_name": certificate["track_name"],
                "level_number": certificate["level_number"],
                "level_name": certificate["level_name"],
                "exercises_completed": certificate["exercises_completed"],
                "exercises_total": certificate["exercises_total"],
                "issued_on": certificate["issued_on"],
                "issued_display": certificate["issued_display"],
                "issuer": certificate["issuer"],
                "message": "Certificate is valid and matches a completed level record.",
            }

    return invalid


@router.get("/tracks/{track_slug}")
def get_track(
    track_slug: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get track details with levels and labs"""
    track = db.query(Track).options(
        joinedload(Track.levels).joinedload(Level.labs)
    ).filter(Track.slug == track_slug).first()

    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    # is_active hides a track from the PUBLIC range browse list; it must not cut
    # a student off from labs their course assigns. The Course page deep-links
    # through here (/exercises?labId=..&courseId=.. resolves the lab's track and
    # redirects), so filtering is_active in the query made every course whose
    # track was hidden bounce back to the dashboard with no explanation.
    # Staff always pass; a learner passes when a course they are enrolled in
    # assigns a lab in this track.
    if not track.is_active:
        staff = bool(getattr(current_user, "is_admin", False)) or \
            getattr(current_user, "role", "") in ("admin", "instructor")
        if not staff:
            level_ids = [lv.id for lv in track.levels]
            has_course_access = False
            if level_ids:
                has_course_access = db.query(CourseLabAssignment.id).join(
                    Lab, Lab.id == CourseLabAssignment.lab_id
                ).join(
                    CourseEnrollment,
                    CourseEnrollment.course_id == CourseLabAssignment.course_id,
                ).filter(
                    Lab.level_id.in_(level_ids),
                    CourseEnrollment.user_id == current_user.id,
                ).first() is not None
            if not has_course_access:
                raise HTTPException(status_code=404, detail="Track not found")
    
    completed_ids = get_user_completions(db, current_user.id)
    accessible_course_lab_ids = get_accessible_exclusive_lab_ids(db, current_user.id)
    visible_lab_ids = _visible_lab_ids(track, current_user, accessible_course_lab_ids)
    current_lab_id = get_current_lab(
        db, current_user.id, track, completed_ids, visible_lab_ids
    )

    # Get active session if any
    active_session = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.status == "running"
    ).first()

    from app.models import LevelQuiz

    contract_statuses = competency_reviews.learner_statuses(
        db,
        current_user,
        [lab.slug for level in track.levels for lab in level.labs],
    )
    level_ids = [level.id for level in track.levels]
    quiz_level_ids = {
        row[0]
        for row in db.query(LevelQuiz.level_id).filter(
            LevelQuiz.level_id.in_(level_ids),
            LevelQuiz.is_active == True,
        ).all()
    } if level_ids else set()

    levels_data = []
    for level in sorted(track.levels, key=lambda l: l.level_number):
        labs_data = []
        for lab in sorted(level.labs, key=lab_order_key):
            # Hide labs that aren't visible to this user
            if not _is_lab_visible(lab, current_user, accessible_course_lab_ids):
                continue
            
            is_completed = lab.id in completed_ids
            is_unlocked = is_lab_unlocked(
                db, current_user.id, lab, completed_ids,
                current_user.is_admin, visible_lab_ids,
            )
            is_current = lab.id == current_lab_id
            is_active = active_session and active_session.lab_id == lab.id
            
            # Parse JSON fields
            try:
                objectives = json.loads(lab.objectives) if lab.objectives else []
            except Exception:
                objectives = []

            prerequisites = _json_list(getattr(lab, "prerequisites", None))
            mapped_skills = _json_list(getattr(lab, "mapped_skills", None))
            assessment_criteria = _json_list(getattr(lab, "assessment_criteria", None))
            mitre_attack = _json_list(getattr(lab, "mitre_attack", None))
            
            try:
                tools = json.loads(lab.tools) if lab.tools else []
            except Exception:
                tools = []
            
            # Generate scenario_brief if not set (first 150 chars of scenario)
            scenario_brief = lab.scenario_brief if lab.scenario_brief else None
            if not scenario_brief and lab.scenario:
                scenario_brief = lab.scenario[:150] + "..." if len(lab.scenario) > 150 else lab.scenario
            
            labs_data.append({
                "id": lab.id,
                "name": lab.name,
                "slug": lab.slug,
                "description": lab.description,
                "scenario_brief": scenario_brief,
                "difficulty": lab.difficulty,
                "contract_status": contract_statuses.get(lab.slug),
                # The SOC track routes Launch by category (soc-triage ->
                # /soc/triage, soc-ruletest -> /soc/ruletest, else /soc/hunt).
                # Omitting it made every socir exercise fall through to the hunt
                # console, so triage and ruletest scenarios 404'd as "Hunt
                # Unavailable".
                "category": lab.category,
                "duration_minutes": lab.duration_minutes,
                "estimated_time": lab.duration_minutes,
                "objectives": objectives,
                "learning_outcomes": objectives,
                "prerequisites": prerequisites,
                "mapped_skills": mapped_skills,
                "assessment_criteria": assessment_criteria,
                "mitre_attack": mitre_attack,
                "tools": tools,
                "is_completed": is_completed,
                "is_unlocked": is_unlocked,
                "is_current": is_current,
                "is_active": is_active,
                "is_lab_active": lab.is_active,  # Lab's active status (different from session active)
                "workbook": lab.workbook,
                "chapter_id": lab.chapter_id,
                "chapter_name": lab.chapter_name,
                "chapter_label": chapter_label(lab.chapter_id),
                "primary_competency": lab.primary_competency,
                "framework_refs": lab.framework_refs_list,
                "measurable_outcome": lab.measurable_outcome,
                "requires_kvm": bool(getattr(lab, 'requires_kvm', False)),
                "counts_toward_certificate": bool(getattr(lab, 'counts_toward_certificate', True)),
            })
        
        # Only include levels that have at least one lab (after filtering inactive labs)
        if len(labs_data) == 0:
            continue

        required_labs_data = [
            lab for lab in labs_data if lab.get("counts_toward_certificate", True)
        ]
        level_completed = sum(1 for lab in required_labs_data if lab["is_completed"])
        has_quiz = level.id in quiz_level_ids
        levels_data.append({
            "id": level.id,
            "level_number": level.level_number,
            "name": level.name,
            "description": level.description,
            "total_labs": len(required_labs_data),
            "completed_labs": level_completed,
            "is_complete": bool(required_labs_data) and level_completed == len(required_labs_data),
            "has_quiz": has_quiz,
            "labs": labs_data,
        })
    
    # Count only active, certificate-required labs from the filtered data.
    total_labs = sum(level_data["total_labs"] for level_data in levels_data)
    completed_labs = sum(
        level_data["completed_labs"] for level_data in levels_data
    )
    
    track_shared_containers = []

    return {
        "track": {
            "id": track.id,
            "name": track.name,
            "slug": track.slug,
            "description": track.description,
            "icon": track.icon,
            "color": track.color,
            "total_labs": total_labs,
            "completed_labs": completed_labs,
            "progress_percent": round(completed_labs / total_labs * 100) if total_labs > 0 else 0,
            "levels": levels_data,
            "shared_containers": track_shared_containers,
            "kvm_available": _track_kvm_available(levels_data),
        }
    }


def _track_kvm_available(levels_data) -> bool:
    """True unless a lab in this track needs KVM and the host lacks it.

    The probe only runs for tracks that contain shared-VM labs, so plain
    Docker tracks never pay the container-probe cost.
    """
    any_kvm_lab = any(
        lab.get("requires_kvm") for level in levels_data for lab in level["labs"]
    )
    if not any_kvm_lab:
        return True
    from app.services.docker_manager import host_kvm_available
    return host_kvm_available()


# ==================== Progress Endpoints ====================

@router.get("/progress")
def get_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get user's overall progress across all tracks"""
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
    ).filter(Track.is_active == True).all()
    
    completed_ids = get_user_completions(db, current_user.id)
    accessible_course_lab_ids = get_accessible_exclusive_lab_ids(db, current_user.id)

    total_labs = 0
    total_completed = 0
    track_progress = []

    for track in tracks:
        # Count only visible labs
        track_labs = sum(
            len([l for l in level.labs if _is_lab_visible(l, current_user, accessible_course_lab_ids)])
            for level in track.levels
        )
        track_completed = sum(
            1 for level in track.levels
            for lab in level.labs
            if _is_lab_visible(lab, current_user, accessible_course_lab_ids) and lab.id in completed_ids
        )
        total_labs += track_labs
        total_completed += track_completed
        
        track_progress.append({
            "track_id": track.id,
            "track_name": track.name,
            "track_slug": track.slug,
            "total_labs": track_labs,
            "completed_labs": track_completed,
            "progress_percent": round(track_completed / track_labs * 100) if track_labs > 0 else 0
        })
    
    # Get recent completions
    recent = db.query(LabCompletion).options(
        joinedload(LabCompletion.lab)
    ).filter(
        LabCompletion.user_id == current_user.id
    ).order_by(LabCompletion.completed_at.desc()).limit(5).all()
    
    return {
        "total_labs": total_labs,
        "total_completed": total_completed,
        "overall_progress": round(total_completed / total_labs * 100) if total_labs > 0 else 0,
        "tracks": track_progress,
        "recent_completions": [{
            "lab_name": c.lab.name,
            "completed_at": c.completed_at.isoformat() if c.completed_at else None
        } for c in recent]
    }


# ==================== Flag Submission ====================

def _assert_lab_accessible(db: Session, user, lab):
    """Raise 404 if `lab` is not visible to `user` (mirrors get_lab_details).

    Endpoints that load a lab by client-supplied id -- hints, flag submission --
    must apply the same visibility rules as the detail view, or a user can read
    hints for / brute-force flags against inactive, draft, or course-exclusive
    labs they are not entitled to see.
    """
    if not lab.is_active and not user.is_admin:
        raise HTTPException(status_code=404, detail="Lab not found")
    vis = getattr(lab, 'visibility', 'public')
    is_legacy_exclusive = getattr(lab, 'is_course_exclusive', False)
    if not user.is_admin and (vis in ('course', 'pending_public') or is_legacy_exclusive):
        if lab.id not in get_accessible_exclusive_lab_ids(db, user.id):
            raise HTTPException(status_code=404, detail="Lab not found")
    if not user.is_admin and vis == 'draft':
        if getattr(lab, 'created_by', None) != user.id:
            raise HTTPException(status_code=404, detail="Lab not found")


@router.post("/labs/{lab_id}/submit-flag")
@limiter.limit("10/minute")
def submit_flag(
    request: Request,
    lab_id: int,
    flag_data: FlagSubmitRequest,
    background_tasks: BackgroundTasks,
    course_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Submit flag for validation. Pass course_id to allow resubmission for course credit."""

    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")
    _assert_lab_accessible(db, current_user, lab)

    # Get flag_hash directly from database to ensure we have the latest value
    from sqlalchemy import text
    flag_hash_result = db.execute(
        text("SELECT flag_hash FROM labs WHERE id = :lab_id"),
        {"lab_id": lab_id}
    ).fetchone()
    db_flag_hash = flag_hash_result[0] if flag_hash_result else None

    # Per-student flag: when the launch path seeded a unique flag into this
    # student's session containers, its hash lives on the LabSession row
    # (seeded_flag_hash) and becomes the grading key. The shared lab hash is
    # only the fallback, so a copied classmate flag will not grade correct on
    # a lab that seeds per-student values. Read the newest session row even when
    # its hash is NULL: an older seeded session must not grade a newer one.
    expected_hash = _expected_flag_hash(
        db, current_user.id, lab_id, db_flag_hash
    )

    # Check if already completed (only count completions with actual flag submissions)
    existing = db.query(LabCompletion).filter(
        LabCompletion.user_id == current_user.id,
        LabCompletion.lab_id == lab_id,
        LabCompletion.flag_submitted.isnot(None),
        LabCompletion.flag_submitted != ""
    ).first()

    # Course-aware resubmission: allow if completion is stale in course context
    allow_resubmit = False
    attempt_cutoff = None
    if existing and course_id is not None:
        from app.routers.courses import is_completed_in_course
        if not is_completed_in_course(db, current_user.id, course_id, lab_id):
            allow_resubmit = True
            # Determine cutoff: max(enrolled_at, latest_reset_at)
            enrollment = db.query(CourseEnrollment).filter(
                CourseEnrollment.course_id == course_id,
                CourseEnrollment.user_id == current_user.id,
            ).first()
            if enrollment:
                attempt_cutoff = enrollment.enrolled_at
                latest_reset = db.query(func.max(CourseCompletionReset.reset_at)).filter(
                    CourseCompletionReset.course_id == course_id,
                    CourseCompletionReset.user_id == current_user.id,
                    CourseCompletionReset.lab_id == lab_id,
                ).scalar()
                if latest_reset and latest_reset > attempt_cutoff:
                    attempt_cutoff = latest_reset

    if existing and not allow_resubmit:
        # Still auto-stop any running session to free resources
        session = db.query(LabSession).filter(
            LabSession.user_id == current_user.id,
            LabSession.lab_id == lab_id,
            LabSession.status.in_(["running", "starting"])
        ).first()
        if session:
            session.status = "stopped"
            db.commit()
            def _cleanup_already_completed(user_id: int, lab_slug: str):
                try:
                    docker_manager.destroy_lab_environment(user_id=user_id, lab_slug=lab_slug)
                    logger.info(f"Auto-stopped lab {lab_slug} after re-submission (already completed)")
                except Exception as e:
                    logger.warning(f"Failed to auto-stop lab {lab_slug}: {e}")
            background_tasks.add_task(_cleanup_already_completed, current_user.id, lab.slug)
        return {
            "correct": True,
            "message": "You have already completed this lab!",
            "already_completed": True
        }
    
    # Check rate limit
    if check_rate_limit(db, current_user.id, lab_id):
        raise HTTPException(
            status_code=429,
            detail="Too many attempts. Please wait 60 seconds."
        )
    
    # Get and normalize flag (strip whitespace only, preserve case)
    submitted_flag = flag_data.flag.strip()
    
    if not submitted_flag:
        raise HTTPException(status_code=400, detail="Flag is required")
    
    # Hash submitted flag
    submitted_hash = hashlib.sha256(submitted_flag.encode()).hexdigest()
    
    # Get attempt count (only count incorrect attempts to show accurate attempt number)
    attempt_query = db.query(func.count(FlagAttempt.id)).filter(
        FlagAttempt.user_id == current_user.id,
        FlagAttempt.lab_id == lab_id,
        FlagAttempt.is_correct == False
    )
    if attempt_cutoff:
        attempt_query = attempt_query.filter(FlagAttempt.attempted_at >= attempt_cutoff)
    attempt_count = attempt_query.scalar() + 1
    
    # Check if correct using constant-time comparison to prevent timing attacks
    is_correct = bool(expected_hash) and hmac.compare_digest(submitted_hash, expected_hash)
    
    # Log attempt
    attempt = FlagAttempt(
        user_id=current_user.id,
        lab_id=lab_id,
        flag_submitted=submitted_flag[:50],  # Truncate for storage
        is_correct=is_correct
    )
    db.add(attempt)
    
    if is_correct:
        # Time on task, measured from the FIRST session this user opened for
        # this lab rather than from whichever one happens to be running now.
        #
        # Measuring from the running session made the number reset every time a
        # student restarted a lab, so anyone who restarted before submitting
        # looked instantaneous: a student with four sessions and six hours of
        # windows on one exercise was reported at one minute, and a 33-second
        # gap between a restart and a submit truncated to a flat zero. Read as
        # engagement, that is not merely wrong, it invites an accusation.
        #
        # Restarts are ordinary. A session expires, a lab is reset, a student
        # comes back the next evening. None of that means the work restarted.
        # Sum the session windows rather than measuring wall clock from the
        # first start. Plain elapsed time counts the days a student spends away
        # between sittings: across this platform's completions it leaves the
        # median untouched at 18.7 minutes but drags the mean to 225, because a
        # handful of learners start on Monday and finish on Wednesday. Summing
        # windows gives the same median and a mean of 37.
        #
        # A window runs from a session's start to whichever comes first: the
        # next session's start, its own expiry, or now.
        sessions = db.query(LabSession).filter(
            LabSession.user_id == current_user.id,
            LabSession.lab_id == lab_id,
        ).order_by(LabSession.started_at.asc()).all()

        now_utc = datetime.now(timezone.utc)

        def _utc(value):
            return value.replace(tzinfo=timezone.utc) if value and value.tzinfo is None else value

        time_spent = None
        started_at_value = None
        total_seconds = 0.0
        for index, sess in enumerate(sessions):
            start = _utc(sess.started_at)
            if not start or start > now_utc:
                continue
            if started_at_value is None:
                started_at_value = sess.started_at
            candidates = [now_utc]
            expires = _utc(sess.expires_at)
            if expires:
                candidates.append(expires)
            if index + 1 < len(sessions):
                nxt = _utc(sessions[index + 1].started_at)
                if nxt:
                    candidates.append(nxt)
            end = min(candidates)
            if end > start:
                total_seconds += (end - start).total_seconds()

        if started_at_value is not None:
            # Round rather than truncate. int() turned every sub-minute solve
            # into a zero, which reads as "did no work" instead of "was quick".
            time_spent = max(1, round(total_seconds / 60))

        # Still elapsed time inside those windows, not attention: nothing
        # records when a session actually ends (stopped_at is set on 11 of 153
        # rows), so a student who walks away mid-session is counted as present.
        # An honest upper bound, which is what the column has always claimed.
        
        # Get hints used
        hints_query = db.query(func.count(FlagAttempt.id)).filter(
            FlagAttempt.user_id == current_user.id,
            FlagAttempt.lab_id == lab_id,
            FlagAttempt.flag_submitted.like("HINT%")
        )
        if attempt_cutoff:
            hints_query = hints_query.filter(FlagAttempt.attempted_at >= attempt_cutoff)
        hints_used = hints_query.scalar()
        
        # Check if there's an existing completion record (possibly with empty flag_submitted)
        # This can happen if hints created a placeholder completion
        existing_completion = db.query(LabCompletion).filter(
            LabCompletion.user_id == current_user.id,
            LabCompletion.lab_id == lab_id
        ).first()
        
        if existing_completion:
            # Update the existing completion record
            existing_completion.flag_submitted = submitted_flag
            existing_completion.attempts = attempt_count
            existing_completion.hints_used = hints_used
            existing_completion.time_spent_minutes = time_spent
            # Keep the earliest start we have ever seen for this completion.
            if started_at_value and not existing_completion.started_at:
                existing_completion.started_at = started_at_value
            existing_completion.completed_at = datetime.now(timezone.utc)
        else:
            # Create new completion
            _mapping = mapping_for_lab(lab)
            completion = LabCompletion(
                user_id=current_user.id,
                lab_id=lab_id,
                flag_submitted=submitted_flag,
                attempts=attempt_count,
                hints_used=hints_used,
                time_spent_minutes=time_spent,
                # Record it, so the number above can be checked rather than
                # trusted. It was NULL on 73 of 79 completions.
                started_at=started_at_value,
                competency_model_version=_mapping["model_version"],
                competency_mapping=json.dumps(_mapping, sort_keys=True),
                lab_difficulty_snapshot=lab.difficulty if lab else None,
            )
            db.add(completion)
        try:
            db.commit()
        except IntegrityError:
            # Two submissions can race between the read above and the insert.
            # The unique (user_id, lab_id) index decides; the loser updates the
            # winner's row instead of surfacing a 500.
            db.rollback()
            existing_completion = db.query(LabCompletion).filter(
                LabCompletion.user_id == current_user.id,
                LabCompletion.lab_id == lab_id,
            ).first()
            if existing_completion is None:
                raise
            existing_completion.flag_submitted = submitted_flag
            existing_completion.attempts = attempt_count
            existing_completion.hints_used = hints_used
            existing_completion.time_spent_minutes = time_spent
            if started_at_value and not existing_completion.started_at:
                existing_completion.started_at = started_at_value
            existing_completion.completed_at = datetime.now(timezone.utc)
            db.commit()

        # Emit the Cyber DNA activity event. The adapter maps the lab to
        # competencies and the DNA package stores evidence in its own tables.
        # A valid solve must not fail because the DNA context is unavailable.
        completion_row = existing_completion or completion
        if completion_row is not None:
            try:
                from app.services.dna_events import emit_completion_event

                emit_completion_event(db, current_user.id, completion_row, lab)
            except Exception as dna_error:
                logger.warning(
                    "Cyber DNA event failed for user %s lab %s: %s",
                    current_user.id,
                    lab_id,
                    dna_error,
                )

        # Record deterministic flag evidence in the Release 6 ledger. This is
        # a background task with its own session so a ledger failure cannot
        # turn a correct flag into an error response.
        if completion_row is not None and completion_row.id is not None:
            try:
                from app.services.evidence_adapters import (
                    record_flag_evidence_for_completion,
                )

                background_tasks.add_task(
                    record_flag_evidence_for_completion,
                    current_user.id,
                    lab_id,
                    completion_row.id,
                )
            except Exception as evidence_error:
                logger.warning(
                    "Could not schedule flag evidence for user %s lab %s: %s",
                    current_user.id,
                    lab_id,
                    evidence_error,
                )

        # Check and award course achievements in background
        # (uses its own DB session since the request session closes after response)
        def _run_achievement_check(user_id: int, lab_id_inner: int):
            bg_db = SessionLocal()
            try:
                from app.services.achievements import check_achievements
                check_achievements(bg_db, user_id, lab_id_inner)
            except Exception as e:
                logger.warning(f"Achievement check failed for user {user_id} lab {lab_id_inner}: {e}")
            finally:
                bg_db.close()

        background_tasks.add_task(_run_achievement_check, current_user.id, lab_id)

        # Auto-stop the lab to save resources (background — Docker cleanup can take 45s+).
        # session is bound only in the already-completed branch above, which
        # returns early; on a first correct submission it was never assigned, so
        # every first solve raised UnboundLocalError after the completion had
        # already committed -- a 500 and a "Submission failed" toast for a solve
        # that actually counted. Look it up here.
        session = db.query(LabSession).filter(
            LabSession.user_id == current_user.id,
            LabSession.lab_id == lab_id,
            LabSession.status.in_(["running", "starting"])
        ).first()
        if session:
            session.status = "stopped"
            db.commit()

            def _cleanup_lab(user_id: int, lab_slug: str):
                try:
                    docker_manager.destroy_lab_environment(
                        user_id=user_id, lab_slug=lab_slug,
                    )
                    logger.info(f"Auto-stopped lab {lab_slug} after flag submission")
                except Exception as e:
                    logger.warning(f"Failed to auto-stop lab {lab_slug}: {e}")

            background_tasks.add_task(_cleanup_lab, current_user.id, lab.slug)
        
        # Get next lab
        next_lab = None
        if lab.level:
            completed_ids = get_user_completions(db, current_user.id)
            next_lab_id = get_current_lab(
                db, current_user.id, lab.level.track, completed_ids,
                _visible_lab_ids(
                    lab.level.track, current_user,
                    get_accessible_exclusive_lab_ids(db, current_user.id),
                ),
            )
            if next_lab_id:
                next = db.query(Lab).filter(Lab.id == next_lab_id).first()
                if next:
                    next_lab = {"id": next.id, "name": next.name, "slug": next.slug}
        
        logger.info(f"User {current_user.username} completed lab {lab.slug}")

        time_to_solve = None
        if session and session.started_at:
            delta = datetime.now(timezone.utc) - session.started_at.replace(tzinfo=timezone.utc)
            time_to_solve = int(delta.total_seconds())

        log_activity(db, EventTypes.FLAG_CORRECT,
                      actor_id=current_user.id, target_type="lab",
                      target_id=lab.id, target_label=lab.name,
                      detail={"time_to_solve_seconds": time_to_solve,
                              "attempts": attempt_count,
                              "hints_used": hints_used},
                      commit=False)
        log_activity(db, EventTypes.LAB_COMPLETED,
                      actor_id=current_user.id, target_type="lab",
                      target_id=lab.id, target_label=lab.name,
                      commit=False)
        db.commit()

        return {
            "correct": True,
            "message": "🎉 Congratulations! Flag accepted!",
            "next_lab": next_lab,
            # Celebration metadata: shown in the capture overlay, not used for
            # grading. time_to_solve is elapsed session time, so it includes
            # reading and thinking, not just the final command.
            "attempts": attempt_count,
            "hints_used": hints_used,
            "time_to_solve_seconds": time_to_solve,
        }
    else:
        log_activity(db, EventTypes.FLAG_INCORRECT,
                      actor_id=current_user.id, target_type="lab",
                      target_id=lab.id, target_label=lab.name,
                      commit=False)
        db.commit()

        # Provide feedback based on attempt count
        hint_available = attempt_count >= 3

        format_hint = _wrong_flag_hint(submitted_flag, expected_hash)
        return {
            "correct": False,
            "message": f"Incorrect flag. Attempt #{attempt_count}. {format_hint}",
            "format_hint": format_hint,
            "attempts": attempt_count,
            "hint_available": hint_available
        }


# ==================== Hints ====================

@router.get("/labs/{lab_id}/hint")
def get_hint(
    lab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get next hint for a lab (with time-based unlocking support)"""
    
    try:
        lab = db.query(Lab).filter(Lab.id == lab_id).first()
        if not lab:
            raise HTTPException(status_code=404, detail="Lab not found")
        _assert_lab_accessible(db, current_user, lab)

        # Hints use the same {target.X} grammar as the scenario, so they need
        # the active session to resolve addresses.
        session = db.query(LabSession).filter(
            LabSession.user_id == current_user.id,
            LabSession.lab_id == lab_id,
            LabSession.status == "running",
        ).first()

        # Parse hints (support both old string format and new object format)
        try:
            hints = json.loads(lab.hints) if lab.hints else []
        except Exception:
            hints = []

        if not hints:
            return {"hint": None, "message": "No hints available for this lab"}

        # Normalize hints to object format
        normalized_hints = []
        for hint in hints:
            if isinstance(hint, str):
                # Old format: plain string
                normalized_hints.append({
                    "text": hint,
                    "unlock_after_minutes": 0
                })
            else:
                # New format: object with text and unlock_after_minutes
                normalized_hints.append(hint)

        # Get lab start time
        lab_completion = db.query(LabCompletion).filter(
            LabCompletion.user_id == current_user.id,
            LabCompletion.lab_id == lab_id
        ).first()

        if lab_completion and lab_completion.started_at:
            lab_started_at = lab_completion.started_at
            # Ensure timezone-aware datetime
            if lab_started_at.tzinfo is None:
                lab_started_at = lab_started_at.replace(tzinfo=timezone.utc)
        else:
            # Fallback: use first flag attempt or hint request time
            first_attempt = db.query(FlagAttempt.attempted_at).filter(
                FlagAttempt.user_id == current_user.id,
                FlagAttempt.lab_id == lab_id
            ).order_by(FlagAttempt.attempted_at.asc()).first()

            if first_attempt:
                lab_started_at = first_attempt[0]
                # Ensure timezone-aware datetime
                if lab_started_at.tzinfo is None:
                    lab_started_at = lab_started_at.replace(tzinfo=timezone.utc)
            else:
                # First interaction - set start time now
                lab_started_at = datetime.now(timezone.utc)

            # Create or update LabCompletion record with started_at
            if not lab_completion:
                _mapping = mapping_for_lab(lab)
                lab_completion = LabCompletion(
                    user_id=current_user.id,
                    lab_id=lab_id,
                    started_at=lab_started_at,
                    attempts=0,
                    hints_used=0,
                    competency_model_version=_mapping["model_version"],
                    competency_mapping=json.dumps(_mapping, sort_keys=True),
                    lab_difficulty_snapshot=lab.difficulty if lab else None,
                )
                db.add(lab_completion)
            else:
                lab_completion.started_at = lab_started_at

            db.commit()

        # Calculate elapsed time in minutes
        minutes_elapsed = (datetime.now(timezone.utc) - lab_started_at).total_seconds() / 60

        # Filter hints available based on time
        available_hints = [
            h for h in normalized_hints
            if h.get("unlock_after_minutes", 0) <= minutes_elapsed
        ]

        if not available_hints:
            # No hints unlocked yet
            next_hint = normalized_hints[0]
            minutes_until_unlock = next_hint.get("unlock_after_minutes", 0) - minutes_elapsed
            seconds_until_unlock = max(0, int(minutes_until_unlock * 60))
            return {
                "hint": None,
                "message": f"First hint unlocks in {int(minutes_until_unlock)} minutes",
                "next_unlock_in_minutes": int(minutes_until_unlock),
                "next_unlock_in_seconds": seconds_until_unlock,
                "hints_available": 0,
                "hints_total": len(normalized_hints)
            }

        # Count hints already given (stored as HINT_REQUEST attempts)
        hints_given = db.query(func.count(FlagAttempt.id)).filter(
            FlagAttempt.user_id == current_user.id,
            FlagAttempt.lab_id == lab_id,
            FlagAttempt.flag_submitted.like("HINT_REQUEST%")
        ).scalar()

        # Check if all available hints have been given
        if hints_given >= len(available_hints):
            # All available hints have been revealed
            if len(available_hints) < len(normalized_hints):
                # There are more hints, but they're locked
                next_locked_hints = [h for h in normalized_hints if h.get("unlock_after_minutes", 0) > minutes_elapsed]
                if next_locked_hints:
                    next_unlock = min(h.get("unlock_after_minutes", 0) for h in next_locked_hints)
                    minutes_until_unlock = next_unlock - minutes_elapsed
                    seconds_until_unlock = max(0, int(minutes_until_unlock * 60))
                    return {
                        "hint": None,  # Don't return a hint, just the message
                        "message": f"All available hints have been revealed. Next hint unlocks in {int(minutes_until_unlock)} minutes",
                        "next_unlock_in_minutes": int(minutes_until_unlock),
                        "next_unlock_in_seconds": seconds_until_unlock,
                        "hints_available": len(available_hints),
                        "hints_revealed": hints_given,
                        "hints_total": len(normalized_hints)
                    }

            return {
                "hint": None,  # Don't return a hint
                "hint_number": len(available_hints),
                "hints_remaining": 0,
                "message": "No more hints available",
                "hints_available": len(available_hints),
                "hints_total": len(normalized_hints)
            }

        log_activity(db, EventTypes.HINT_USED,
                      actor_id=current_user.id, target_type="lab",
                      target_id=lab_id, target_label=lab.name,
                      detail={"hint_number": hints_given + 1},
                      commit=False)

        # Log hint request BEFORE returning (so we track it correctly)
        hint_request = FlagAttempt(
            user_id=current_user.id,
            lab_id=lab_id,
            flag_submitted=f"HINT_REQUEST_{hints_given + 1}",
            is_correct=False
        )
        db.add(hint_request)
        db.commit()

        # Calculate when next hint unlocks (if any)
        next_unlock_info = {}
        # After logging, hints_given + 1 is the current hint number
        current_hint_index = hints_given  # This is the index of the hint we're about to return
        
        if current_hint_index + 1 < len(available_hints):
            # More available hints to reveal immediately
            next_unlock_info["hints_remaining"] = len(available_hints) - current_hint_index - 1
        elif len(available_hints) < len(normalized_hints):
            # Next hint is time-locked
            next_locked_hints = [h for h in normalized_hints if h.get("unlock_after_minutes", 0) > minutes_elapsed]
            if next_locked_hints:
                next_unlock = min(h.get("unlock_after_minutes", 0) for h in next_locked_hints)
                minutes_until_unlock = next_unlock - minutes_elapsed
                seconds_until_unlock = max(0, int(minutes_until_unlock * 60))
                next_unlock_info["next_unlock_in_minutes"] = int(minutes_until_unlock)
                next_unlock_info["next_unlock_in_seconds"] = seconds_until_unlock

        current_hint = available_hints[current_hint_index]
        return {
            "hint": render_lab_text(current_hint["text"], lab, session),
            "hint_number": current_hint_index + 1,
            "point_cost": current_hint.get("point_cost", 0),
            "hints_available": len(available_hints),
            "hints_total": len(normalized_hints),
            **next_unlock_info
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting hint for lab {lab_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve hint. Please try again or contact an administrator."
        )







# ==================== Lab Launch (Extended) ====================

@router.get("/labs/{lab_id}")
def get_lab_details(
    lab_id: int,
    course_id: int = None,
    launch: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get detailed lab info for active lab view"""

    from app.services.lti import verify_launch_grant

    lti_bypass = verify_launch_grant(launch, current_user.id, lab_id)

    lab = db.query(Lab).options(
        joinedload(Lab.level).joinedload(Level.track)
    ).filter(Lab.id == lab_id).first()

    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")

    # Hide inactive labs from non-admin users (admins can access all labs for testing)
    if not lab.is_active and not current_user.is_admin:
        raise HTTPException(
            status_code=404,
            detail="Lab not found"
        )

    # Block course/pending_public labs for non-enrolled users (also check legacy is_course_exclusive)
    vis = getattr(lab, 'visibility', 'public')
    is_legacy_exclusive = getattr(lab, 'is_course_exclusive', False)
    if (
        not lti_bypass
        and not current_user.is_admin
        and (vis in ('course', 'pending_public') or is_legacy_exclusive)
    ):
        accessible = get_accessible_exclusive_lab_ids(db, current_user.id)
        if lab.id not in accessible:
            raise HTTPException(status_code=404, detail="Lab not found")
    # Block draft labs for non-owners
    if not current_user.is_admin and vis == 'draft':
        if getattr(lab, 'created_by', None) != current_user.id:
            raise HTTPException(status_code=404, detail="Lab not found")

    # Bypass sequential track locking when accessing via a course assignment
    course_bypass = False
    if not current_user.is_admin:
        if course_id:
            # Explicit course_id passed (from course view deep-link)
            enrolled = db.query(CourseEnrollment).filter(
                CourseEnrollment.course_id == course_id,
                CourseEnrollment.user_id == current_user.id,
            ).first()
            assigned = db.query(CourseLabAssignment).filter(
                CourseLabAssignment.course_id == course_id,
                CourseLabAssignment.lab_id == lab_id,
            ).first()
            if enrolled and assigned:
                course_bypass = True
        else:
            # No course_id passed — auto-detect for course-visibility labs
            # so students enrolled in a course can always open their assigned labs
            vis = getattr(lab, 'visibility', 'public')
            if vis in ('course', 'pending_public'):
                accessible = get_accessible_exclusive_lab_ids(db, current_user.id)
                if lab.id in accessible:
                    course_bypass = True

    completed_ids = get_user_completions(db, current_user.id)
    # Prerequisite chains only count labs this user can see; a hidden draft or
    # course-only lab would otherwise become an uncompletable prerequisite.
    visible_lab_ids = _visible_lab_ids(
        lab.level.track, current_user,
        get_accessible_exclusive_lab_ids(db, current_user.id),
    )
    is_unlocked = is_lab_unlocked(
        db, current_user.id, lab, completed_ids,
        current_user.is_instructor, visible_lab_ids,
    )

    if not is_unlocked and not course_bypass and not current_user.is_instructor and not lti_bypass:
        raise HTTPException(
            status_code=403,
            detail="This lab is locked. Complete previous labs first."
        )
    
    # Get active session
    session = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.lab_id == lab_id,
        LabSession.status == "running"
    ).first()
    
    # Parse JSON fields
    try:
        objectives = json.loads(lab.objectives) if lab.objectives else []
    except Exception:
        objectives = []
    
    try:
        tools = json.loads(lab.tools) if lab.tools else []
    except Exception:
        tools = []
    
    try:
        hints = json.loads(lab.hints) if lab.hints else []
    except Exception:
        hints = []

    # Assessment policy: learners do not receive hints or the workbook. Staff
    # keep the full material for running and grading the exam.
    from app.services.exam_mode import is_exam_lab, materials_hidden_for

    exam_mode = is_exam_lab(lab.slug)
    exam_hidden = materials_hidden_for(current_user.role, lab.slug)
    if exam_hidden:
        hints = []
    
    # Parse hostnames. When show_target_ips is set, surface the computed IP so
    # the scenario page can pre-fill the /etc/hosts block; otherwise the IP stays
    # hidden (ip=None) and the student discovers it by scanning.
    hostnames_data = []
    try:
        hostnames_raw = json.loads(lab.hostnames) if lab.hostnames else []
        if session and hostnames_raw:
            reveal_ips = should_reveal_target_ips(lab, session)
            subnet_base = ".".join(session.network_subnet.split("/")[0].split(".")[:3]) if reveal_ips else None
            for hostname_entry in hostnames_raw:
                hostname = hostname_entry.get('hostname', '')
                description = hostname_entry.get('description', '')
                offset = hostname_entry.get('ip_offset', '')
                ip = f"{subnet_base}.{offset}" if (subnet_base and offset) else None

                hostnames_data.append({
                    "hostname": hostname,
                    "description": description,
                    "ip": ip
                })
    except Exception as e:
        logger.warning(f"Failed to parse hostnames for lab {lab_id}: {e}")
        hostnames_data = []
    
    # Get hint count used (only if hints exist)
    hints_used = 0
    available_hints_count = len(hints)
    
    if hints:
        hints_used = db.query(func.count(FlagAttempt.id)).filter(
            FlagAttempt.user_id == current_user.id,
            FlagAttempt.lab_id == lab_id,
            FlagAttempt.flag_submitted.like("HINT_REQUEST%")
        ).scalar()
        
        # Calculate available hints based on time (only if hints have time-based unlocking)
        try:
            normalized_hints = []
            has_time_based = False
            for hint in hints:
                if isinstance(hint, str):
                    normalized_hints.append({"text": hint, "unlock_after_minutes": 0})
                else:
                    normalized_hints.append(hint)
                    if hint.get("unlock_after_minutes", 0) > 0:
                        has_time_based = True
            
            # Only calculate time-based availability if hints have unlock times
            if has_time_based:
                lab_completion = db.query(LabCompletion).filter(
                    LabCompletion.user_id == current_user.id,
                    LabCompletion.lab_id == lab_id
                ).first()
                
                if lab_completion and lab_completion.started_at:
                    lab_started_at = lab_completion.started_at
                    if lab_started_at.tzinfo is None:
                        lab_started_at = lab_started_at.replace(tzinfo=timezone.utc)
                    minutes_elapsed = (datetime.now(timezone.utc) - lab_started_at).total_seconds() / 60
                    available_hints_count = len([h for h in normalized_hints if h.get("unlock_after_minutes", 0) <= minutes_elapsed])
        except Exception:
            pass  # Fallback to total count if calculation fails
    
    # Generate scenario_brief if not set (first 150 chars of scenario)
    scenario_brief = lab.scenario_brief if lab.scenario_brief else None
    if not scenario_brief and lab.scenario:
        scenario_brief = lab.scenario[:150] + "..." if len(lab.scenario) > 150 else lab.scenario
    
    # Get all previously requested hints
    requested_hints = []
    if hints and hints_used > 0:
        try:
            # Normalize hints
            normalized_hints = []
            for hint in hints:
                if isinstance(hint, str):
                    normalized_hints.append({"text": hint, "unlock_after_minutes": 0})
                else:
                    normalized_hints.append(hint)
            
            # Calculate which hints were available (for time-based unlocking)
            available_hints_list = normalized_hints
            if any(h.get("unlock_after_minutes", 0) > 0 for h in normalized_hints):
                lab_completion = db.query(LabCompletion).filter(
                    LabCompletion.user_id == current_user.id,
                    LabCompletion.lab_id == lab_id
                ).first()
                
                if lab_completion and lab_completion.started_at:
                    lab_started_at = lab_completion.started_at
                    if lab_started_at.tzinfo is None:
                        lab_started_at = lab_started_at.replace(tzinfo=timezone.utc)
                    minutes_elapsed = (datetime.now(timezone.utc) - lab_started_at).total_seconds() / 60
                    available_hints_list = [h for h in normalized_hints if h.get("unlock_after_minutes", 0) <= minutes_elapsed]
            
            # Get the first N hints that were requested (hints are given in order)
            for i in range(min(hints_used, len(available_hints_list))):
                requested_hints.append({
                    "text": render_lab_text(available_hints_list[i]["text"], lab, session),
                    "number": i + 1
                })
        except Exception as e:
            logger.warning(f"Failed to reconstruct requested hints: {e}")
    
    # Build the device inventory even when target IPs are hidden in RangeBox
    # mode. The inventory answers "what is in this lab?"; the IP list answers
    # "where is it?" only when the session is allowed to reveal addresses.
    topo_nodes_raw = []
    try:
        topo_nodes_raw = json.loads(lab.topology_nodes) if lab.topology_nodes else []
    except Exception as e:
        logger.warning(f"Failed to parse topology for lab {lab_id}: {e}")

    lab_devices = [
        {
            "id": node.get("id", ""),
            "label": node.get("label", ""),
            "type": node.get("type", "server"),
        }
        for node in topo_nodes_raw
        if isinstance(node, dict)
    ]

    # Compute target IPs for opted-in labs and VPN-only sessions.
    target_ips = []
    if should_reveal_target_ips(lab, session):
        try:
            # Parse subnet base: "10.100.6.0/24" -> "10.100.6"
            subnet_base = ".".join(session.network_subnet.split("/")[0].split(".")[:3])
            for node in topo_nodes_raw:
                offset = node.get("ip_offset", "")
                if offset:
                    target_ips.append({
                        "id": node.get("id", ""),
                        "label": node.get("label", ""),
                        "type": node.get("type", "server"),
                        "ip": f"{subnet_base}.{offset}"
                    })
        except Exception as e:
            logger.warning(f"Failed to compute target IPs for lab {lab_id}: {e}")

    contract_status = competency_reviews.learner_statuses(
        db, current_user, [lab.slug]
    ).get(lab.slug)

    return {
        "lab": {
            "id": lab.id,
            "name": lab.name,
            "slug": lab.slug,
            "description": lab.description,
            "scenario": render_lab_text(lab.scenario, lab, session) if lab.scenario else None,
            "scenario_brief": scenario_brief,
            "difficulty": lab.difficulty,
            "contract_status": contract_status,
            "category": lab.category,
            "duration_minutes": lab.duration_minutes,
            "objectives": objectives,
            "tools": tools,
            "devices": lab_devices,
            "hints_total": len(hints),
            "hints_available": available_hints_count,
            "hints_used": hints_used,
            "hint_point_costs": [h.get("point_cost", 0) for h in hints if isinstance(h, dict)],
            "requested_hints": requested_hints,  # All previously requested hints
            "is_completed": lab.id in completed_ids,
            "workbook": None if exam_hidden else lab.workbook,
            "exam_mode": exam_mode,
            "exam_materials_hidden": exam_hidden,
            "chapter_id": lab.chapter_id,
            "chapter_name": lab.chapter_name,
            "chapter_label": chapter_label(lab.chapter_id),
            "primary_competency": lab.primary_competency,
            "framework_refs": lab.framework_refs_list,
            "measurable_outcome": lab.measurable_outcome,
            "ics_techniques": json.loads(lab.ics_techniques) if getattr(lab, 'ics_techniques', None) else []
        },
        "track": {
            "name": lab.level.track.name if lab.level else None,
            "slug": lab.level.track.slug if lab.level else None,
            "color": lab.level.track.color if lab.level else None
        } if lab.level else None,
        "level": {
            "number": lab.level.level_number if lab.level else None,
            "name": lab.level.name if lab.level else None
        } if lab.level else None,
        "session": {
            "id": session.id,
            "status": session.status,
            "network_subnet": session.network_subnet,
            "rangebox_enabled": session.rangebox_enabled,
            "started_at": session.started_at.isoformat() if session.started_at else None,
            "expires_at": (session.expires_at.isoformat() + "Z") if session.expires_at else None,
            "is_paused": session.paused_at is not None,
            "paused_at": session.paused_at.isoformat() if session.paused_at else None,
            "paused_seconds": int(session.paused_seconds or 0),
            "pause_reason": session.pause_reason,
            "time_remaining_seconds": max(
                0,
                int(
                    (
                        session.expires_at.replace(tzinfo=timezone.utc)
                        - (
                            session.paused_at.replace(tzinfo=timezone.utc)
                            if session.paused_at
                            else datetime.now(timezone.utc)
                        )
                    ).total_seconds()
                ),
            ) if session.expires_at else 0,
            "duration_minutes": lab.duration_minutes or 120
        } if session else None,
        "hostnames": hostnames_data,
        "target_ips": target_ips,
    }
