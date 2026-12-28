"""
Admin routes for user, lab, and session management
"""

from starlette.concurrency import run_in_threadpool
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    status,
    Request,
    Query,
    Response,
    UploadFile,
)
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Literal, Union
from datetime import datetime, timezone, timedelta
import asyncio
import csv
import io
import json
import os
import re
import logging
import threading
import uuid as _uuid

from pydantic import BaseModel, Field

from app.ratelimit import create_limiter
from app.api_errors import api_error

from app.database import engine, get_db
from app.models import (
    SecurityEvent,
    User, Lab, LabSession, WireGuardConfig, LabCompletion, FlagAttempt, Level, Track, ActivityEvent,
)
from app.schemas import (
    UserAdminResponse,
    UserDetailResponse,
    LabCompletionDetail,
    LabSessionResponse,
    CreateUserRequest,
    UpdateUserRequest,
    ResetPasswordRequest,
    UpdateLabRequest,
    LabCreate,
    UserPage,
    _password_policy_error,
)
from app.auth import (
    get_current_admin_user,
    get_current_institution_admin_user,
    get_password_hash,
    set_user_password_hash,
    validate_privileged_password,
    revoke_all_user_tokens,
    verify_password,
)
from app import entitlement
from app.services import lab_tools
from app.security.dependencies import require_permission
from app.security.permissions import PolicyDecision
from app.services import auth_sessions
from app.services import nice_framework
from app.services import mail
from app.services import mfa as mfa_service
from app.services import reauth as reauth_service
from app.services.docker_manager import (
    DockerManager,
    get_subnet_id,
    validate_lab_compose,
)
from app.services.wireguard_manager import WireGuardManager
from app.services.audit import log_admin_action, AuditActions
from app.services.export_labels import csv_with_labels
from app.services.activity import log_activity, EventTypes
from app.services.achievements import resolve_achievement_label
from app.services.backups import backup_directory, create_database_backup
from app.services.backup_sql import UnsafeBackupError, validate_sql_dump
from app.services.erasure import erase_user, ErasureBlocked
from app.services.password_breach import enforce_password_breach_check
from app.services.run_state import run_state_dir
from app.services.file_lock import open_locked
from app.services.spreadsheet_safety import neutralize_cell
from app.services.lab_naming import parse_lab_slug
from app.services.curriculum_manifest import chapter_id_for_workbook
from app.services.framework_map import resolve as resolve_framework
from app.services import exercise_transfer
from app.services import data_labels
from app.services.user_transfer import (
    export_users as build_user_export,
    import_users as apply_user_import,
)
from app.pagination import normalize_page, page_meta, paginate
from app.export_reason import require_export_reason
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Rate limiter for admin endpoints
limiter = create_limiter()

# A plain SQL snapshot of a large classroom install is still small next to the
# lab images, but cap the upload so a bad request cannot fill the disk.
MAX_BACKUP_UPLOAD_BYTES = 512 * 1024 * 1024

docker_manager = DockerManager()
wireguard_manager = WireGuardManager(
    api_url=settings.WG_API_URL,
    api_key=settings.WG_API_KEY
)


# ==================== User Management ====================


def _platform_admin(user: User) -> bool:
    return (getattr(user, "role", "") or "") == "admin"


def _scope_users(query, actor: User):
    """Restrict an account query to the actor's institution."""
    if _platform_admin(actor):
        return query
    return query.filter(User.institution_id == actor.institution_id)


def _visible_user_or_404(db: Session, actor: User, user_id: int) -> User:
    user = _scope_users(db.query(User), actor).filter(User.id == user_id).first()
    if user is None:
        # Do not reveal whether another tenant's account exists.
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/users", response_model=Union[List[UserAdminResponse], UserPage])
def list_users(
    page: int | None = Query(None, ge=1),
    per_page: int | None = Query(None, ge=1, le=200),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
):
    """List users without side effects.

    A platform admin sees every institution; an institution admin sees only its
    own tenant. Without ``page``/``per_page`` this keeps the original array
    response; supplying either returns a page envelope with totals.

    VPN state is refreshed by the dedicated ``/vpn/sync`` endpoint and the
    scheduler, not by this GET: a read must not call Peer Manager or write to
    the database.
    """
    query = _scope_users(db.query(User), admin).order_by(User.id)
    if page is None and per_page is None:
        return query.all()

    page, per_page = normalize_page(page, per_page)
    users, total = paginate(query, page, per_page)
    return {"users": users, **page_meta(total, page, per_page)}


@router.get("/users/pending", response_model=List[UserAdminResponse])
def list_pending_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
):
    """List users awaiting approval in the actor's institution."""
    query = db.query(User).filter(
        User.is_approved == False, User.is_active == True
    )
    return _scope_users(query, admin).all()


@router.get("/users/locked", response_model=List[UserAdminResponse])
def list_locked_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
):
    """List locked accounts in the actor's institution."""
    query = db.query(User).filter(User.is_locked == True)
    return _scope_users(query, admin).all()


@router.get("/users/export")
@limiter.limit("10/minute")
def export_users(
    request: Request,
    reason: str = Depends(require_export_reason),
    include_avatars: bool = Query(False),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Download every account as a portable JSON file.

    Password hashes are included so migrated users keep their existing
    passwords. MFA, trusted devices, VPN peers, sessions, and learning progress
    are intentionally excluded. Treat the download as sensitive.
    """
    payload = build_user_export(db, include_avatars=include_avatars)
    payload["reason"] = reason
    payload["exported_by"] = admin.username
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    filename = f"swocts-cyber-range-users-{stamp}.json"

    log_admin_action(
        action=AuditActions.USERS_EXPORTED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="users",
        details={
            "reason": reason,
            "user_count": payload["user_count"],
            "include_avatars": include_avatars,
        },
        ip_address=request.client.host if request.client else None,
    )

    return Response(
        content=json.dumps(payload, indent=2, default=str),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )


@router.post("/users/import")
@limiter.limit("5/minute")
def import_users(
    request: Request,
    body: dict,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Import accounts from a portable export.

    ``dry_run`` validates the file and reports what would happen without
    writing. ``update`` replaces matching usernames instead of skipping them.
    """
    payload = body.get("payload", body)
    update = bool(body.get("update", False))
    dry_run = bool(body.get("dry_run", False))
    include_erased = bool(body.get("include_erased", False))

    try:
        result = apply_user_import(
            db,
            payload,
            update=update,
            dry_run=dry_run,
            include_erased=include_erased,
            protect_user_id=admin.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    log_admin_action(
        action=AuditActions.USERS_IMPORTED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="users",
        details={
            "dry_run": dry_run,
            "update": update,
            "include_erased": include_erased,
            "created": result["created"],
            "updated": result["updated"],
            "skipped": result["skipped"],
            "errors": result["errors"],
            "user_count": result["user_count"],
        },
        ip_address=request.client.host if request.client else None,
    )

    return {"dry_run": dry_run, **result}


@router.get("/users/{user_id}", response_model=UserAdminResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
):
    """Get a specific user in the actor's institution."""
    return _visible_user_or_404(db, admin, user_id)


class MfaResetRequest(BaseModel):
    reason: str = Field(..., min_length=10, max_length=500)
    admin_password: str = Field(..., min_length=1, max_length=128)
    totp_code: str | None = Field(None, min_length=6, max_length=16)


class BulkToggleRequest(BaseModel):
    lab_ids: list[int] = Field(default_factory=list)
    is_active: bool = True


class RestoreRequest(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)


class ComposeUpdateRequest(BaseModel):
    compose_file: str = Field("", max_length=200_000)


class ImpersonateLaunchRequest(BaseModel):
    user_id: int = Field(..., ge=1)
    lab_slug: str = Field(..., min_length=1, max_length=150)


class StressTestRequest(BaseModel):
    level: int = Field(1, ge=1, le=4)
    users: int = Field(45, ge=1, le=500)
    concurrent_spawns: int = Field(5, ge=1, le=50)
    lab_slug: str | None = Field(None, max_length=150)


class StressCancelRequest(BaseModel):
    run_id: str = Field(..., min_length=1, max_length=100)


@router.post("/users/{user_id}/mfa/reset", summary="Reset another account's MFA")
def reset_user_mfa(
    user_id: int,
    body: MfaResetRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_institution_admin_user),
    _decision: PolicyDecision = Depends(require_permission("mfa.reset")),
):
    """Reset MFA after a fresh password + MFA reauthentication.

    The operator must prove possession of their own credentials, the reason is
    recorded, and the target's sessions and refresh families are revoked. This
    is the supported recovery path for a lost authenticator; there is no
    unauthenticated reset endpoint.
    """
    target = _visible_user_or_404(db, actor, user_id)
    target_had_mfa = bool(target.mfa_enabled)
    method = reauth_service.verify_credentials(
        db, actor, body.admin_password, body.totp_code
    )
    actor_session = reauth_service.session_for_user(db, actor)
    if actor_session is not None:
        reauth_service.mark_reauthenticated(db, actor, actor_session)
    if method == "recovery":
        remaining = mfa_service.recovery_remaining(actor)
        background_tasks.add_task(
            mail.send_recovery_code_used_email,
            to_email=actor.email or "",
            username=actor.username,
            display_name=getattr(actor, "display_name", "") or actor.username,
            remaining_codes=remaining,
            request_base=str(request.base_url),
        )

    target.totp_secret = None
    target.mfa_enabled = False
    target.mfa_failed_attempts = 0
    target.mfa_locked_until = None
    target.mfa_last_failed_at = None
    mfa_service.clear_recovery_codes(db, target, commit=False)
    from app.auth import bump_security_version

    bump_security_version(target)
    db.commit()

    revoked = auth_sessions.revoke_all_for_user(db, target.id, "mfa_reset")
    revoke_all_user_tokens(target.username)

    from app.services import security_events

    security_events.record(
        "auth.mfa_reset",
        severity="critical",
        actor=actor,
        target_type="user",
        target_id=target.id,
        target_label=target.username,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        request_id=request.headers.get("x-request-id"),
        detail={
            "reason": body.reason,
            "sessions_revoked": revoked,
            "target_has_mfa_before": target_had_mfa,
        },
    )
    security_events.mark_request_recorded()
    log_admin_action(
        action="MFA_RESET",
        admin_user_id=actor.id,
        admin_username=actor.username,
        target_type="user",
        target_id=target.id,
        target_identifier=target.username,
        details={"reason": body.reason, "sessions_revoked": revoked},
        ip_address=request.client.host if request.client else None,
    )
    return {
        "reset": True,
        "user_id": target.id,
        "username": target.username,
        "sessions_revoked": revoked,
    }


@router.get("/users/{user_id}/details", response_model=UserDetailResponse)
def get_user_details(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
):
    """Get detailed user information with completions and statistics"""
    user = _visible_user_or_404(db, admin, user_id)
    
    # Get completions with lab information - only for enabled labs
    completions_query = db.query(LabCompletion, Lab).join(Lab).options(
        joinedload(Lab.level).joinedload(Level.track)
    ).filter(
        LabCompletion.user_id == user_id,
        Lab.is_active == True
    ).order_by(LabCompletion.completed_at.desc())
    
    completions_data = []
    total_hints = 0
    total_attempts = 0
    total_time = 0
    labs_with_time = 0
    
    for completion, lab in completions_query.all():
        # Get track and level info
        track_name = None
        level_number = None
        if lab.level:
            level_number = lab.level.level_number
            if lab.level.track:
                track_name = lab.level.track.name
        
        completions_data.append(LabCompletionDetail(
            lab_id=lab.id,
            lab_name=lab.name,
            lab_slug=lab.slug,
            track_name=track_name,
            level_number=level_number,
            chapter_id=lab.chapter_id,
            chapter_name=lab.chapter_name,
            completed_at=completion.completed_at,
            attempts=completion.attempts,
            hints_used=completion.hints_used,
            time_spent_minutes=completion.time_spent_minutes
        ))
        
        total_hints += completion.hints_used
        total_attempts += completion.attempts
        if completion.time_spent_minutes:
            total_time += completion.time_spent_minutes
            labs_with_time += 1
    
    # Get flag attempts count
    flag_attempts_count = db.query(func.count(FlagAttempt.id)).filter(
        FlagAttempt.user_id == user_id
    ).scalar() or 0
    
    # Calculate average time per lab
    average_time = None
    if labs_with_time > 0:
        average_time = round(total_time / labs_with_time, 1)
    
    # Get active sessions
    active_sessions = db.query(LabSession).filter(
        LabSession.user_id == user_id,
        LabSession.status == "running"
    ).all()
    
    sessions_data = []
    for session in active_sessions:
        lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
        if lab:
            targets = docker_manager.get_lab_targets(user_id, lab.slug)
            sessions_data.append(LabSessionResponse(
                id=session.id,
                lab_id=session.lab_id,
                lab_name=lab.name,
                lab_slug=lab.slug,
                network_subnet=session.network_subnet,
                status=session.status,
                started_at=session.started_at,
                expires_at=session.expires_at,
                targets=[{"name": t["name"], "ip": t["ip"], "ports": t.get("ports", [])} for t in targets]
            ))
    
    # Build response
    return UserDetailResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        student_id=user.student_id,
        first_name=user.first_name,
        last_name=user.last_name,
        is_active=user.is_active,
        is_approved=user.is_approved,
        is_admin=user.is_admin,
        role=user.role or ("admin" if user.is_admin else "student"),
        is_locked=user.is_locked,
        failed_attempts=user.failed_attempts,
        locked_at=user.locked_at,
        vpn_registered=user.vpn_registered,
        must_change_password=user.must_change_password,
        created_at=user.created_at,
        last_login_at=user.last_login_at,
        equipped_title=user.equipped_title,
        password_login_disabled=user.password_login_disabled,
        total_labs_completed=len(completions_data),
        total_flag_attempts=flag_attempts_count,
        total_hints_used=total_hints,
        average_time_per_lab=average_time,
        completions=completions_data,
        active_sessions=sessions_data
    )


@router.post("/users/{user_id}/labs/{lab_id}/reset")
@limiter.limit("10/minute")
def reset_user_lab(
    request: Request,
    user_id: int,
    lab_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Reset a lab for a user, allowing them to replay it"""
    # Validate user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Validate lab exists
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")
    
    # Check if completion exists
    completion = db.query(LabCompletion).filter(
        LabCompletion.user_id == user_id,
        LabCompletion.lab_id == lab_id
    ).first()
    
    if not completion:
        return {
            "message": f"Lab '{lab.name}' has not been completed by user '{user.username}'. Nothing to reset.",
            "reset": False
        }
    
    try:
        # Check for active session and stop it if exists
        active_session = db.query(LabSession).filter(
            LabSession.user_id == user_id,
            LabSession.lab_id == lab_id,
            LabSession.status == "running"
        ).first()
        
        if active_session:
            try:
                docker_manager.destroy_lab_environment(
                    user_id=user_id,
                    lab_slug=lab.slug
                )
                active_session.status = "stopped"
                db.commit()
                logger.info(f"Stopped active session for lab {lab.slug} (user {user_id}) during reset")
            except Exception as e:
                logger.warning(f"Failed to stop Docker environment during lab reset: {e}")
                # Continue with reset even if Docker cleanup fails
                active_session.status = "stopped"
                db.commit()
        
        # Delete all flag attempts (includes hint requests)
        db.query(FlagAttempt).filter(
            FlagAttempt.user_id == user_id,
            FlagAttempt.lab_id == lab_id
        ).delete()
        
        # Delete completion record
        db.delete(completion)
        db.commit()
        
        # Audit log
        log_admin_action(
            action=AuditActions.LAB_RESET,
            admin_user_id=admin.id,
            admin_username=admin.username,
            target_type="lab",
            target_id=lab_id,
            target_identifier=f"{lab.slug} (user: {user.username})",
            details={
                "user_id": user_id,
                "user_username": user.username,
                "lab_id": lab_id,
                "lab_name": lab.name,
                "lab_slug": lab.slug
            },
            ip_address=request.client.host if request.client else None
        )
        
        return {
            "message": f"Lab '{lab.name}' has been reset for user '{user.username}'. They can now replay this lab.",
            "reset": True
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error resetting lab {lab_id} for user {user_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to reset lab: {str(e)}"
        )


def _enforce_privileged_cap(db: Session):
    """Entitlement cap on instructor/admin accounts (None = unlimited).

    The platform setting ``max_privileged_accounts`` overrides the edition
    default. Set it to 0 for unlimited, or to a positive count to allow more
    instructors and administrators on the same install.
    """
    from app.services.settings_service import get_setting_fresh

    configured = get_setting_fresh(db, "max_privileged_accounts")
    limit: int | None
    if configured is None:
        limit = entitlement.privileged_account_limit()
    else:
        try:
            limit = int(str(configured).strip())
        except (TypeError, ValueError):
            limit = entitlement.privileged_account_limit()
    if limit is None or limit <= 0:
        return
    count = db.query(User).filter(User.role.in_(("instructor", "admin"))).count()
    if count >= limit:
        edition = f"OCR-{entitlement.edition_name().capitalize()}"
        raise HTTPException(
            status_code=403,
            detail=(
                f"{edition} includes {limit} privileged account(s) (admin or "
                f"instructor) and this install has {count}. Raise "
                f"'max_privileged_accounts' in Admin -> Settings -> Security or "
                f"see LICENSING.md."
            ),
        )


@router.post("/users/create", response_model=UserAdminResponse)
@limiter.limit("5/minute")
async def create_user(
    request: Request,
    user_data: CreateUserRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("user creation")
    ),
):
    """Create a new user - rate limited to 5 per minute"""
    # Check for existing username or email
    existing = db.query(User).filter(
        (User.username == user_data.username) |
        (User.email == user_data.email)
    ).first()
    
    if existing:
        if existing.username == user_data.username:
            raise api_error(400, "username_taken", "Username already exists")
        if existing.email == user_data.email:
            raise api_error(400, "email_taken", "Email already exists")
    
    # Check student_id separately only if provided (allow multiple NULL values)
    if user_data.student_id:
        existing_student = db.query(User).filter(User.student_id == user_data.student_id).first()
        if existing_student:
            raise api_error(400, "student_id_taken", "Student ID already exists")
    
    # Determine role and is_admin with backward compatibility
    if getattr(user_data, 'role', None) is not None:
        role = user_data.role
        is_admin = (role == 'admin')
    elif user_data.is_admin:
        role = 'admin'
        is_admin = True
    else:
        role = 'student'
        is_admin = False

    if not _platform_admin(admin):
        if role == "admin":
            raise HTTPException(
                status_code=403,
                detail="Only a platform administrator can create platform admins.",
            )
        if (
            user_data.institution_id is not None
            and user_data.institution_id != admin.institution_id
        ):
            raise HTTPException(
                status_code=403,
                detail="An institution admin can only create users in its institution.",
            )

    # Stricter password policy for privileged accounts
    if role in ('instructor', 'admin'):
        policy_error = validate_privileged_password(user_data.password)
        if policy_error:
            raise HTTPException(status_code=400, detail=policy_error)
        _enforce_privileged_cap(db)

    await enforce_password_breach_check(db, user_data.password)

    age_band = user_data.age_band
    consent_reference = (user_data.parental_consent_reference or "").strip() or None
    if age_band == "under_13" and not consent_reference:
        raise HTTPException(
            status_code=422,
            detail=(
                "An institution parental or guardian consent reference is "
                "required to create an under-13 account."
            ),
        )
    is_minor = age_band in {"under_13", "13_15", "16_17"}

    hashed_password = await run_in_threadpool(get_password_hash, user_data.password)
    user = User(
        username=user_data.username,
        email=user_data.email,
        student_id=user_data.student_id,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        hashed_password=hashed_password,  # rehash stamp set below
        is_approved=user_data.is_approved,
        is_admin=is_admin,
        role=role,
        institution_id=(user_data.institution_id or admin.institution_id or "default"),
        age_band=age_band,
        is_minor=is_minor,
        # Every new account starts private. Public scoreboards and certificate
        # verification require an explicit opt-in by the account holder.
        show_on_scoreboard=False,
        scoreboard_name_mode="anonymous",
        certificates_public=False,
        email_notifications=False,
        parental_consent_reference=consent_reference,
        parental_consent_recorded_at=(
            datetime.now(timezone.utc) if consent_reference else None
        ),
    )
    user.password_rehashed_at = datetime.now(timezone.utc)
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Audit log
    log_admin_action(
        action=AuditActions.USER_CREATED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="user",
        target_id=user.id,
        target_identifier=user.username,
        details={
            "email": user.email,
            "is_admin": user.is_admin,
            "role": user.role,
            "is_approved": user.is_approved,
            "age_band": user.age_band,
            "is_minor": user.is_minor,
            "parental_consent_recorded": bool(user.parental_consent_recorded_at),
        },
        ip_address=request.client.host if request.client else None
    )
    
    return user


@router.put("/users/{user_id}", response_model=UserAdminResponse)
def update_user(
    user_id: int,
    user_request: UpdateUserRequest,
    http_request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("user update")
    ),
):
    """Update user details"""
    user = _visible_user_or_404(db, admin, user_id)
    was_approved = bool(user.is_approved)
    if not _platform_admin(admin):
        if user_request.role == "admin" or user_request.is_admin is True:
            raise HTTPException(
                status_code=403,
                detail="Only a platform administrator can promote an account to admin.",
            )
        if (
            user_request.institution_id is not None
            and user_request.institution_id != admin.institution_id
        ):
            raise HTTPException(
                status_code=403,
                detail="An institution admin cannot move an account between institutions.",
            )

    # Password changes are a separate, re-authenticated action. Allowing them
    # through the general profile update would bypass the reset audit, rate
    # limit, and token revocation.
    if user_request.password is not None:
        raise HTTPException(
            status_code=400,
            detail="Password changes must use the dedicated reset-password action",
        )

    # Track changes for audit log
    changes = {}
    
    # Update username if provided
    if user_request.username is not None:
        # Check if new username already exists (excluding current user)
        existing_username = db.query(User).filter(
            User.username == user_request.username,
            User.id != user_id
        ).first()
        if existing_username:
            raise api_error(400, "username_taken", "Username already exists")
        changes['username'] = {'old': user.username, 'new': user_request.username}
        user.username = user_request.username
    
    # Update email if provided
    if user_request.email is not None:
        # Check if new email already exists (excluding current user)
        existing_email = db.query(User).filter(
            User.email == user_request.email,
            User.id != user_id
        ).first()
        if existing_email:
            raise api_error(400, "email_taken", "Email already exists")
        changes['email'] = {'old': user.email, 'new': user_request.email}
        user.email = user_request.email
    
    # Update optional profile details if provided
    if user_request.first_name is not None:
        changes['first_name'] = {'old': user.first_name, 'new': user_request.first_name}
        user.first_name = user_request.first_name
    if user_request.last_name is not None:
        changes['last_name'] = {'old': user.last_name, 'new': user_request.last_name}
        user.last_name = user_request.last_name
    if user_request.organization is not None:
        changes['organization'] = {'old': user.organization, 'new': user_request.organization}
        user.organization = user_request.organization
    if user_request.institution_id is not None:
        changes['institution_id'] = {
            'old': getattr(user, 'institution_id', None),
            'new': user_request.institution_id,
        }
        user.institution_id = user_request.institution_id
    
    # Update account flags
    if user_request.is_active is not None:
        changes['is_active'] = {'old': user.is_active, 'new': user_request.is_active}
        user.is_active = user_request.is_active
    if user_request.is_approved is not None:
        changes['is_approved'] = {'old': user.is_approved, 'new': user_request.is_approved}
        user.is_approved = user_request.is_approved
    # Entitlement cap: block promotion of a non-privileged account to a
    # privileged role once the cap is reached
    _requested_role = user_request.role
    if _requested_role is None and user_request.is_admin:
        _requested_role = 'admin'
    if (_requested_role in ('instructor', 'admin')
            and getattr(user, 'role', 'student') not in ('instructor', 'admin')):
        _enforce_privileged_cap(db)

    # Handle role and is_admin with backward compatibility
    if user_request.role is not None:
        # Explicit role update — sync is_admin to match
        old_role = getattr(user, 'role', 'student')
        changes['role'] = {'old': old_role, 'new': user_request.role}
        user.role = user_request.role
        new_is_admin = (user_request.role == 'admin')
        if user.is_admin != new_is_admin:
            changes['is_admin'] = {'old': user.is_admin, 'new': new_is_admin}
            user.is_admin = new_is_admin
    elif user_request.is_admin is not None:
        # Legacy is_admin update — derive role from it
        changes['is_admin'] = {'old': user.is_admin, 'new': user_request.is_admin}
        user.is_admin = user_request.is_admin
        if user_request.is_admin:
            derived_role = 'admin'
        else:
            # Demoting from admin: fall back to current role if it's not admin, else student
            current_role = getattr(user, 'role', 'student')
            derived_role = current_role if current_role != 'admin' else 'student'
        old_role = getattr(user, 'role', 'student')
        if old_role != derived_role:
            changes['role'] = {'old': old_role, 'new': derived_role}
            user.role = derived_role

    # Update must_change_password flag (only if column exists)
    if user_request.must_change_password is not None:
        try:
            old_value = getattr(user, 'must_change_password', False)
            changes['must_change_password'] = {'old': old_value, 'new': user_request.must_change_password}
            user.must_change_password = user_request.must_change_password
        except AttributeError:
            # Column doesn't exist yet - skip this update
            logger.warning("must_change_password column does not exist in database. Migration required.")

    # Privacy and age band. Under-13 accounts must retain a consent reference.
    # model_fields_set distinguishes "field omitted" from an explicit null used
    # to clear an age band back to "not stated".
    reference_provided = "parental_consent_reference" in user_request.model_fields_set
    age_band_provided = "age_band" in user_request.model_fields_set
    new_reference = (
        (user_request.parental_consent_reference or "").strip() or None
        if reference_provided
        else user.parental_consent_reference
    )
    new_age_band = user_request.age_band if age_band_provided else user.age_band
    if new_age_band == "under_13" and not new_reference:
        raise HTTPException(
            status_code=422,
            detail=(
                "An institution parental or guardian consent reference is "
                "required for an under-13 account."
            ),
        )
    if reference_provided:
        changes["parental_consent_reference"] = {
            "old": bool(user.parental_consent_reference),
            "new": bool(new_reference),
        }
        user.parental_consent_reference = new_reference
        user.parental_consent_recorded_at = (
            datetime.now(timezone.utc) if new_reference else None
        )
    if age_band_provided:
        old_age_band = user.age_band
        old_is_minor = bool(user.is_minor)
        changes["age_band"] = {"old": old_age_band, "new": new_age_band}
        user.age_band = new_age_band
        user.is_minor = new_age_band in {"under_13", "13_15", "16_17"}
        changes["is_minor"] = {"old": old_is_minor, "new": bool(user.is_minor)}
        if user.is_minor:
            user.show_on_scoreboard = False
            user.scoreboard_name_mode = "anonymous"
            user.certificates_public = False

    if any(
        key in changes
        for key in ("role", "institution_id", "is_active", "is_approved", "is_admin")
    ):
        from app.auth import bump_security_version

        bump_security_version(user)
    db.commit()
    db.refresh(user)

    if bool(user.is_approved) != was_approved and user.email:
        background_tasks.add_task(
            mail.send_account_status_email,
            user_id=user.id,
            email=user.email,
            username=user.username,
            display_name=getattr(user, "display_name", "") or "",
            approved=bool(user.is_approved),
        )

    # Audit log
    log_admin_action(
        action=AuditActions.USER_UPDATED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="user",
        target_id=user.id,
        target_identifier=user.username,
        details=changes,
        ip_address=http_request.client.host if http_request.client else None
    )
    
    return user


@router.post("/users/approve")
def approve_user(
    user_id: int,
    background_tasks: BackgroundTasks,
    approved: bool = True,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Approve or reject a user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    was_approved = bool(user.is_approved)
    user.is_approved = approved
    db.commit()

    if approved:
        log_activity(db, EventTypes.USER_APPROVED,
                      actor_id=admin.id, target_type="user",
                      target_id=user.id, target_label=user.username)
    if approved != was_approved and user.email:
        background_tasks.add_task(
            mail.send_account_status_email,
            user_id=user.id,
            email=user.email,
            username=user.username,
            display_name=getattr(user, "display_name", "") or "",
            approved=approved,
        )

    return {"message": f"User {'approved' if approved else 'rejected'}"}


@router.post("/users/{user_id}/unlock")
def unlock_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Unlock a locked user account"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_locked = False
    user.failed_attempts = 0
    user.locked_at = None
    db.commit()
    
    return {"message": f"User {user.username} unlocked"}


@router.post("/users/{user_id}/reset-password")
@limiter.limit("5/minute")
async def reset_password(
    request: Request,
    user_id: int,
    password_data: ResetPasswordRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Reset another user's password after re-authenticating the admin.

    This is deliberately separate from the general profile update. The action
    re-checks the admin password, revokes every target session, forces a
    password change, and writes a PASSWORD_RESET audit record.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.id == admin.id:
        raise HTTPException(
            status_code=400,
            detail="Use your profile security settings to change your own password",
        )

    if not await run_in_threadpool(
        verify_password, password_data.admin_password, admin.hashed_password
    ):
        log_admin_action(
            action=AuditActions.PASSWORD_RESET,
            admin_user_id=admin.id,
            admin_username=admin.username,
            target_type="user",
            target_id=user.id,
            target_identifier=user.username,
            details={"result": "denied", "reason": "admin_reauthentication_failed"},
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(
            status_code=403,
            detail="Your admin password is incorrect",
        )

    # Stricter password policy when the target account is privileged, and an
    # account-context check for every reset so a temporary password cannot be
    # the user's own name plus a year.
    policy_error = _password_policy_error(
        password_data.new_password,
        username=user.username,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
    )
    if policy_error:
        raise HTTPException(status_code=400, detail=policy_error)
    if user.role in ('instructor', 'admin'):
        policy_error = validate_privileged_password(password_data.new_password)
        if policy_error:
            raise HTTPException(status_code=400, detail=policy_error)

    await enforce_password_breach_check(db, password_data.new_password)

    new_hash = await run_in_threadpool(get_password_hash, password_data.new_password)
    set_user_password_hash(user, new_hash)
    user.is_locked = False
    user.failed_attempts = 0
    user.locked_at = None
    # Privileged accounts always rotate again at next sign-in. A resettable
    # admin password must not become a long-lived shared credential.
    force_change = password_data.must_change_password or user.role in ('instructor', 'admin')
    user.must_change_password = force_change
    db.commit()

    # An admin-driven reset must also invalidate outstanding sessions; otherwise
    # whoever had the old password (or a stolen token) stays logged in.
    revoke_all_user_tokens(user.username)

    # Audit log
    log_admin_action(
        action=AuditActions.PASSWORD_RESET,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="user",
        target_id=user.id,
        target_identifier=user.username,
        details={
            "tokens_revoked": True,
            "must_change_password": force_change,
        },
        ip_address=request.client.host if request.client else None
    )
    
    return {"message": f"Password reset for {user.username}"}


@router.post("/users/{user_id}/force-logout")
def force_logout_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Revoke all active JWT tokens for a user, forcing them to re-authenticate."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    from app.auth import revoke_all_user_tokens
    revoke_all_user_tokens(user.username)

    logger.info(f"Admin {admin.username} force-logged-out user {user.username}")
    return {"message": f"All sessions revoked for {user.username}"}


@router.delete("/users/{user_id}")
@limiter.limit("5/minute")
def delete_user(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("account erasure")
    ),
):
    """Erase an account and its personal data.

    Refuses when the account owns courses (transfer them first) or is the last
    usable administrator. The audit record keeps the admin identity, action and
    timestamp but not the erased person's identifier.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    try:
        result = erase_user(db, user, actor="admin")
    except ErasureBlocked as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        ) from exc

    log_admin_action(
        action=AuditActions.USER_DELETED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="user",
        target_id=None,
        target_identifier=None,
        details={
            "erased": result.deleted,
            "anonymised": result.anonymised,
        },
        ip_address=request.client.host if request.client else None,
    )

    return {
        "message": "User and personal data deleted",
        "erased": result.deleted,
        "anonymised": result.anonymised,
    }


# ==================== Competency Coverage ====================

@router.get("/competency-coverage")
def competency_coverage(
    admin: User = Depends(get_current_admin_user),
):
    """Read-only Release 6 coverage for the contract review queue."""
    from app.services.competency_coverage import coverage_summary

    return coverage_summary()


# ==================== Lab Management ====================

@router.get("/labs")
def list_labs(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """List all labs with track and level information"""
    from sqlalchemy.orm import joinedload
    from app.models import Level
    from app.services.competency_contract import contract_for_lab
    
    labs = db.query(Lab).options(
        joinedload(Lab.level).joinedload(Level.track),
        joinedload(Lab.creator)
    ).all()
    
    # Convert to dict format with track/level info
    result = []
    for lab in labs:
        contract = contract_for_lab(lab.slug) or {}
        lab_dict = {
            "id": lab.id,
            "name": lab.name,
            "slug": lab.slug,
            "description": lab.description,
            "difficulty": lab.difficulty,
            "category": lab.category,
            "duration_minutes": lab.duration_minutes,
            "is_active": lab.is_active,
            "track_name": lab.level.track.name if lab.level and lab.level.track else ("Course Assessments" if getattr(lab, 'visibility', 'public') == 'course' else "Uncategorized"),
            "track_slug": lab.level.track.slug if lab.level and lab.level.track else None,
            "level_name": lab.level.name if lab.level else ("Assessments" if getattr(lab, 'visibility', 'public') == 'course' else "Uncategorized"),
            "level_number": lab.level.level_number if lab.level else None,
            "sort_order": lab.sort_order,
            "is_course_exclusive": getattr(lab, 'is_course_exclusive', False),
            "is_course_available": getattr(lab, 'is_course_available', False),
            "visibility": getattr(lab, 'visibility', 'public'),
            "created_by": getattr(lab, 'created_by', None),
            "created_by_username": lab.creator.username if lab.creator else None,
            "review_status": contract.get("review_status") or "unmapped",
            "reviewed_at": contract.get("reviewed_at"),
            "content_version": contract.get("content_version") or lab.content_version,
            "has_flag": bool(lab.flag_hash),
        }
        result.append(lab_dict)
    
    return result


@router.put("/labs/{lab_id}")
def update_lab(
    lab_id: int,
    request: UpdateLabRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Update lab settings"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")
    
    if request.name is not None:
        lab.name = request.name
    if request.description is not None:
        lab.description = request.description
    if request.difficulty is not None:
        lab.difficulty = request.difficulty
    if request.category is not None:
        lab.category = request.category
    if request.duration_minutes is not None:
        lab.duration_minutes = request.duration_minutes
    if request.prerequisites is not None:
        lab.prerequisites = request.prerequisites
    if request.mapped_skills is not None:
        lab.mapped_skills = request.mapped_skills
    if request.assessment_criteria is not None:
        lab.assessment_criteria = request.assessment_criteria
    if request.mitre_attack is not None:
        lab.mitre_attack = request.mitre_attack
    if request.nice is not None:
        missing = nice_framework.validate_selections(db, request.nice)
        if missing:
            raise HTTPException(
                status_code=400,
                detail="Unknown or inactive NICE components: " + ", ".join(missing),
            )
    if request.is_active is not None:
        lab.is_active = request.is_active
    if request.is_course_exclusive is not None:
        lab.is_course_exclusive = request.is_course_exclusive
    if request.is_course_available is not None:
        lab.is_course_available = request.is_course_available

    # Handle visibility with backward-compat sync to boolean fields
    if request.visibility is not None:
        lab.visibility = request.visibility
        # Keep deprecated boolean fields in sync
        if request.visibility == 'course':
            lab.is_course_exclusive = True
            lab.is_course_available = True
        elif request.visibility == 'public':
            lab.is_course_exclusive = False
            lab.is_course_available = True
        elif request.visibility == 'draft':
            lab.is_course_exclusive = False
            lab.is_course_available = False
        # pending_public keeps current boolean values

    # level_id: explicit null clears (moves to "Course Assessments" bucket); omit key to leave alone
    if 'level_id' in request.model_fields_set:
        new_level_id = request.level_id
        new_level = None
        if new_level_id is not None:
            new_level = db.query(Level).options(
                joinedload(Level.track)
            ).filter(Level.id == new_level_id).first()
            if not new_level:
                raise HTTPException(status_code=400, detail=f"Level {new_level_id} not found")

        # Labs created through the UI keep their level in the slug, because
        # discovery reads it from the directory name. Move them so the next
        # scan does not put them back in the old level. Discovered labs
        # (created_by is None) are managed from disk and keep their slug.
        if (
            lab.created_by is not None
            and new_level is not None
            and lab.level_id != new_level.id
        ):
            try:
                from app.services.lab_upload import relocate_lab, ZipValidationError
            except ImportError:
                relocate_lab = None
            if relocate_lab is not None:
                try:
                    relocate_lab(lab, new_level, db)
                except ZipValidationError as e:
                    raise HTTPException(status_code=400, detail=str(e))

        lab.level_id = new_level_id

    db.commit()
    db.refresh(lab)
    if request.nice is not None:
        nice_framework.set_lab_mappings(
            db,
            lab_id=lab.id,
            selections=request.nice,
            created_by_id=admin.id,
        )
    return {"message": f"Lab {lab.name} updated"}


@router.post("/labs/{lab_id}/approve")
def approve_lab(
    lab_id: int,
    http_request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Approve a lab: change visibility from 'pending_public' to 'public'."""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")

    current_visibility = getattr(lab, 'visibility', 'public')
    if current_visibility != 'pending_public':
        raise HTTPException(
            status_code=400,
            detail=f"Lab visibility is '{current_visibility}', not 'pending_public'. Nothing to approve."
        )

    lab.visibility = 'public'
    lab.is_course_exclusive = False
    lab.is_course_available = True
    db.commit()
    db.refresh(lab)

    log_admin_action(
        action="LAB_APPROVED",
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="lab",
        target_id=lab.id,
        target_identifier=lab.slug,
        details={"old_visibility": "pending_public", "new_visibility": "public"},
        ip_address=http_request.client.host if http_request.client else None
    )

    return {"message": f"Lab '{lab.name}' approved and now public"}


@router.post("/labs/{lab_id}/reject")
def reject_lab(
    lab_id: int,
    http_request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Reject a lab: change visibility from 'pending_public' back to 'course'."""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")

    current_visibility = getattr(lab, 'visibility', 'public')
    if current_visibility != 'pending_public':
        raise HTTPException(
            status_code=400,
            detail=f"Lab visibility is '{current_visibility}', not 'pending_public'. Nothing to reject."
        )

    lab.visibility = 'course'
    lab.is_course_exclusive = True
    lab.is_course_available = True
    db.commit()
    db.refresh(lab)

    log_admin_action(
        action="LAB_REJECTED",
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="lab",
        target_id=lab.id,
        target_identifier=lab.slug,
        details={"old_visibility": "pending_public", "new_visibility": "course"},
        ip_address=http_request.client.host if http_request.client else None
    )

    return {"message": f"Lab '{lab.name}' rejected and moved back to course-only"}


@router.post("/labs/{lab_id}/toggle")
def toggle_lab(
    lab_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Enable or disable a lab"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")
    
    lab.is_active = not lab.is_active
    db.commit()
    
    return {"message": f"Lab {lab.name} {'enabled' if lab.is_active else 'disabled'}"}


@router.post("/labs/bulk-toggle")
def bulk_toggle_labs(
    payload: BulkToggleRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Enable or disable multiple labs at once"""
    lab_ids = payload.lab_ids
    is_active = payload.is_active
    if not lab_ids:
        return {"message": "No labs specified", "count": 0}
    count = db.query(Lab).filter(Lab.id.in_(lab_ids)).update(
        {"is_active": is_active}, synchronize_session="fetch"
    )
    db.commit()
    return {"message": f"{'Enabled' if is_active else 'Disabled'} {count} exercises", "count": count}


# ==================== Session Management ====================

def _active_session_payload(session) -> dict:
    return {
        "id": session.id,
        "user_id": session.user_id,
        "username": session.user.username,
        "lab_name": session.lab.name,
        "lab_slug": session.lab.slug,
        "network_subnet": session.network_subnet,
        "is_diagnostic": bool(session.is_diagnostic),
        "started_at": session.started_at,
        "expires_at": session.expires_at,
    }


@router.get("/sessions/active")
def list_active_sessions(
    page: int | None = Query(None, ge=1),
    per_page: int | None = Query(None, ge=1, le=200),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """List active lab sessions.

    Without ``page``/``per_page`` this keeps the original array response;
    supplying either returns a page envelope with totals.
    """
    query = (
        db.query(LabSession)
        .options(joinedload(LabSession.user), joinedload(LabSession.lab))
        .filter(LabSession.status == "running")
        .order_by(LabSession.id)
    )
    if page is None and per_page is None:
        return [_active_session_payload(s) for s in query.all()]

    page, per_page = normalize_page(page, per_page)
    sessions, total = paginate(query, page, per_page)
    return {
        "sessions": [_active_session_payload(s) for s in sessions],
        **page_meta(total, page, per_page),
    }


@router.get("/sessions/history")
def session_history(
    page: int = 1,
    per_page: int = 50,
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Get paginated session history with optional date range filters."""
    from datetime import datetime as dt_cls

    query = db.query(LabSession).options(
        joinedload(LabSession.user), joinedload(LabSession.lab)
    ).order_by(LabSession.started_at.desc())

    if start_date:
        try:
            sd = dt_cls.fromisoformat(start_date.replace('Z', '+00:00')).replace(tzinfo=None)
            query = query.filter(LabSession.started_at >= sd)
        except (ValueError, TypeError):
            pass

    if end_date:
        try:
            ed = dt_cls.fromisoformat(end_date.replace('Z', '+00:00')).replace(tzinfo=None)
            query = query.filter(LabSession.started_at <= ed)
        except (ValueError, TypeError):
            pass

    total = query.count()
    sessions = query.offset((page - 1) * per_page).limit(per_page).all()

    return {
        "sessions": [{
            "id": s.id,
            "user_id": s.user_id,
            "username": s.user.username,
            "lab_name": s.lab.name,
            "status": s.status,
            "is_diagnostic": bool(s.is_diagnostic),
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "stopped_at": s.stopped_at.isoformat() if s.stopped_at else None
        } for s in sessions],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": max(1, (total + per_page - 1) // per_page),
    }


@router.post("/sessions/terminate/{session_id}")
def terminate_session(
    request: Request,
    session_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Terminate a specific lab session.

    Sync on purpose: destroy_lab_environment performs blocking Docker calls.
    FastAPI runs sync endpoints in the threadpool, so one teardown cannot
    freeze the event loop and the health probe.
    """
    session = db.query(LabSession).filter(LabSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.status != "running":
        raise HTTPException(status_code=400, detail="Session is not running")

    lab_slug = session.lab.slug if session.lab else "unknown"
    try:
        docker_manager.destroy_lab_environment(session.user_id, lab_slug)
    except Exception:
        logger.exception("Failed to terminate session %s", session_id)
        raise HTTPException(status_code=500, detail="Could not terminate the session")

    session.status = "stopped"
    session.stopped_at = datetime.now(timezone.utc)
    db.commit()

    log_admin_action(
        action=AuditActions.SESSION_TERMINATED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="session",
        target_id=session_id,
        target_identifier=f"user {session.user_id}/{lab_slug}",
        details={"user_id": session.user_id, "lab_slug": lab_slug},
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Session terminated"}


@router.post("/sessions/{session_id}/reset-stale")
@limiter.limit("10/minute")
def reset_stale_session(
    request: Request,
    session_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Reset a stale session (DB says running but containers are gone)."""
    session = db.query(LabSession).filter(LabSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.status != "running":
        raise HTTPException(status_code=400, detail="Session is not in running state")

    lab = session.lab
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found for session")

    # Attempt Docker cleanup (safe even if containers are already gone)
    try:
        docker_manager.destroy_lab_environment(session.user_id, lab.slug)
    except Exception as e:
        logger.warning(f"Docker cleanup during stale reset (non-fatal): {e}")

    session.status = "stopped"
    session.stopped_at = datetime.now(timezone.utc)
    db.commit()

    log_admin_action(
        action=AuditActions.STALE_SESSION_RESET,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="session",
        target_id=session_id,
        target_identifier=f"{session.user.username}/{lab.slug}",
        details={"user_id": session.user_id, "username": session.user.username, "lab_slug": lab.slug},
        ip_address=request.client.host if request.client else None
    )

    return {
        "message": f"Stale session reset for {session.user.username}. They can now start a new lab.",
        "session_id": session_id,
    }


@router.post("/sessions/{session_id}/resync-vpn")
@limiter.limit("10/minute")
def resync_session_vpn(
    request: Request,
    session_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Re-sync VPN peer for a session's user."""
    session = db.query(LabSession).filter(LabSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    user = session.user
    wg_config = db.query(WireGuardConfig).filter(WireGuardConfig.user_id == user.id).first()
    if not wg_config:
        raise HTTPException(status_code=404, detail="User has no VPN configuration")

    # Remove existing peer (ignore failure if already gone)
    try:
        wireguard_manager.remove_peer(wg_config.public_key)
    except Exception:
        pass

    # Re-add peer
    success = wireguard_manager.add_peer(wg_config.public_key, wg_config.client_ip)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to re-register VPN peer")

    # Re-apply firewall rules
    try:
        docker_manager.ensure_vpn_firewall_rules()
    except Exception as e:
        logger.warning(f"Firewall rule refresh during VPN resync (non-fatal): {e}")

    user.vpn_registered = True
    db.commit()

    log_admin_action(
        action=AuditActions.VPN_PEER_RESYNCED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="session",
        target_id=session_id,
        target_identifier=user.username,
        details={"user_id": user.id, "username": user.username, "client_ip": wg_config.client_ip},
        ip_address=request.client.host if request.client else None
    )

    return {
        "message": f"VPN re-synced for {user.username}. Peer re-registered and firewall rules refreshed.",
        "session_id": session_id,
    }


@router.post("/vpn/reconcile-peers")
@limiter.limit("6/minute")
def reconcile_vpn_peers(
    request: Request,
    apply: bool = False,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Prune dead and duplicate WireGuard peers from wg0.

    Historical allocator churn (re-downloads that minted a new key, formula
    changes, deleted users) can leave orphan peers on wg0 that no live config
    owns, and stale-IP peers squatting on an address now assigned to someone
    else. Both break connectivity for the rightful owner (allowed_ips is
    exclusive per peer). This reconciles wg0 against wireguard_configs: it
    removes orphans and repairs IP mismatches.

    Defaults to a DRY RUN (reports what it would change, touches nothing). Pass
    ?apply=true to actually prune and repair. `missing` (DB configs with no live
    peer) is reported for visibility; use the per-user resync to re-add those.
    """
    valid = {
        cfg.public_key.strip(): cfg.client_ip
        for cfg in db.query(WireGuardConfig).all()
        if cfg.public_key and cfg.client_ip
    }
    report = wireguard_manager.reconcile_peers(valid, dry_run=not apply)

    if report.get("error"):
        raise HTTPException(status_code=503, detail=report["error"])

    if apply and (report["removed"] or report["repaired"]):
        try:
            docker_manager.ensure_vpn_firewall_rules()
        except Exception as e:
            logger.warning(f"Firewall refresh after peer reconcile (non-fatal): {e}")
        log_admin_action(
            action=AuditActions.VPN_PEER_RESYNCED,
            admin_user_id=admin.id,
            admin_username=admin.username,
            target_type="vpn",
            target_id=0,
            target_identifier="reconcile-peers",
            details={
                "removed": len(report["removed"]),
                "repaired": len(report["repaired"]),
                "kept": report["kept"],
                "missing": len(report["missing"]),
            },
            ip_address=request.client.host if request.client else None,
        )

    verb = "Pruned" if apply else "Would prune"
    report["message"] = (
        f"{verb} {len(report['removed'])} dead and {len(report['repaired'])} "
        f"stale peer(s); {report['kept']} correct, {len(report['missing'])} "
        f"config(s) with no live peer."
        + ("" if apply else " Dry run: pass apply=true to make changes.")
    )
    return report


@router.post("/sessions/terminate-all")
@limiter.limit("2/minute")
def terminate_all_sessions(
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("terminate all sessions")
    ),
):
    """Emergency: terminate all running sessions - rate limited to 2 per minute"""
    sessions = db.query(LabSession).options(
        joinedload(LabSession.lab)
    ).filter(LabSession.status == "running").all()
    terminated = 0
    
    for session in sessions:
        try:
            docker_manager.destroy_lab_environment(session.user_id, session.lab.slug)
            session.status = "stopped"
            session.stopped_at = datetime.now(timezone.utc)
            terminated += 1
        except Exception as e:
            logger.error(f"Failed to terminate session {session.id}: {e}")
    
    db.commit()
    
    # Audit log
    log_admin_action(
        action=AuditActions.ALL_SESSIONS_TERMINATED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="session",
        details={"sessions_terminated": terminated, "total_sessions": len(sessions)},
        ip_address=request.client.host if request.client else None
    )
    
    return {"message": f"Terminated {terminated} sessions"}


@router.delete("/sessions/history")
@limiter.limit("5/minute")
def clear_session_history(
    request: Request,
    status_filter: str | None = None,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Clear session history (non-running sessions only) - rate limited to 5 per minute"""
    query = db.query(LabSession).filter(LabSession.status != "running")
    
    # Optional filter by status
    if status_filter:
        query = query.filter(LabSession.status == status_filter)
    
    deleted_count = query.delete(synchronize_session=False)
    db.commit()
    
    # Audit log
    log_admin_action(
        action=AuditActions.SESSION_HISTORY_CLEARED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="session",
        details={"deleted_count": deleted_count, "status_filter": status_filter},
        ip_address=request.client.host if request.client else None
    )
    
    return {"message": f"Cleared {deleted_count} session records", "deleted_count": deleted_count}


@router.get("/sessions/health")
def get_sessions_health(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Get live container health for all active sessions.
    Returns detailed container status, resource usage, health status,
    VPN connectivity, stale detection, and container IPs.
    """
    sessions = db.query(LabSession).filter(LabSession.status == "running").all()

    # Build VPN peer lookup (single API call + single DB query)
    vpn_peer_lookup = {}  # user_id -> {connected, registered, last_handshake}
    try:
        peers = wireguard_manager.list_peers()
        if peers:
            pk_to_peer = {p.get("public_key", "").strip(): p for p in peers}
            wg_configs = db.query(WireGuardConfig).all()
            now_utc = datetime.now(timezone.utc)
            for cfg in wg_configs:
                peer_data = pk_to_peer.get(cfg.public_key.strip())
                if peer_data:
                    connected = False
                    last_hs_display = ""
                    raw_hs = peer_data.get("last_handshake") or peer_data.get("last_handshake_time")
                    if raw_hs:
                        try:
                            if isinstance(raw_hs, (int, float)) and raw_hs > 0:
                                hs_dt = datetime.fromtimestamp(raw_hs, tz=timezone.utc)
                            elif isinstance(raw_hs, str):
                                hs_dt = datetime.fromisoformat(raw_hs.replace("Z", "+00:00"))
                            else:
                                hs_dt = None
                            if hs_dt:
                                age_s = (now_utc - hs_dt).total_seconds()
                                connected = age_s <= 180
                                if age_s < 60:
                                    last_hs_display = f"{int(age_s)}s ago"
                                elif age_s < 3600:
                                    last_hs_display = f"{int(age_s // 60)}m ago"
                                elif age_s < 86400:
                                    last_hs_display = f"{int(age_s // 3600)}h ago"
                                else:
                                    last_hs_display = f"{int(age_s // 86400)}d ago"
                        except Exception:
                            pass
                    vpn_peer_lookup[cfg.user_id] = {
                        "connected": connected,
                        "registered": True,
                        "last_handshake": last_hs_display,
                    }
                else:
                    vpn_peer_lookup[cfg.user_id] = {
                        "connected": False,
                        "registered": False,
                        "last_handshake": "",
                    }
    except Exception as e:
        logger.warning(f"Failed to build VPN peer lookup: {e}")

    health_data = []
    for session in sessions:
        lab = session.lab
        user = session.user

        # Get container health from Docker (skip stats for speed;
        # container.stats() blocks ~1-2s per container)
        containers = docker_manager.get_container_health(session.user_id, lab.slug, include_stats=False)

        # Merge container IPs from get_lab_targets
        try:
            targets = docker_manager.get_lab_targets(session.user_id, lab.slug)
            ip_map = {t["name"]: t.get("ip", "") for t in targets}
            for c in containers:
                c["ip"] = ip_map.get(c["name"], "")
        except Exception:
            pass

        # Stale detection: DB says running but no containers exist
        is_stale = len(containers) == 0

        # Calculate time remaining
        now = datetime.now(timezone.utc)
        expires_at = session.expires_at
        if expires_at and expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        time_remaining_seconds = 0
        if expires_at:
            diff = (expires_at - now).total_seconds()
            time_remaining_seconds = max(0, int(diff))

        # VPN status for this user
        has_vpn_config = user.id in vpn_peer_lookup
        vpn_info = vpn_peer_lookup.get(user.id, {
            "connected": False,
            "registered": False,
            "last_handshake": "",
        })

        # RangeBox status for this session
        rangebox_info = {"enabled": bool(session.rangebox_enabled), "status": "not_found"}
        if session.rangebox_enabled:
            try:
                rb_status = docker_manager.get_rangebox_status(session.user_id, lab.slug, include_stats=False)
                rangebox_info["status"] = rb_status.get("status", "not_found")
            except Exception:
                pass
        # Also check for standalone RangeBox bridged to this lab
        if rangebox_info["status"] == "not_found":
            try:
                rb_standalone = docker_manager.get_rangebox_status(session.user_id, "standalone", include_stats=False)
                if rb_standalone.get("status") == "running":
                    # Check if standalone is bridged to this lab network
                    lab_net_name = f"lab_{session.user_id}_{lab.slug}"
                    rb_container = docker_manager.client.containers.get(f"rangebox_{session.user_id}_standalone")
                    rb_networks = rb_container.attrs.get("NetworkSettings", {}).get("Networks", {})
                    if lab_net_name in rb_networks:
                        rangebox_info = {"enabled": True, "status": "running", "mode": "standalone"}
            except Exception:
                pass

        health_data.append({
            "session_id": session.id,
            "user_id": user.id,
            "username": user.username,
            "lab_id": lab.id,
            "lab_name": lab.name,
            "lab_slug": lab.slug,
            "network_subnet": session.network_subnet,
            "started_at": session.started_at.isoformat() if session.started_at else None,
            "expires_at": expires_at.isoformat() if expires_at else None,
            "time_remaining_seconds": time_remaining_seconds,
            "is_diagnostic": bool(session.is_diagnostic),
            "containers": containers,
            "is_stale": is_stale,
            "vpn": {
                "has_config": has_vpn_config,
                "registered": vpn_info.get("registered", False),
                "connected": vpn_info.get("connected", False),
                "last_handshake": vpn_info.get("last_handshake", ""),
            },
            "rangebox": rangebox_info,
            "impersonated_by": None,
        })
        # Add impersonation info if present
        if session.impersonated_by:
            admin_user = db.query(User).filter(User.id == session.impersonated_by).first()
            health_data[-1]["impersonated_by"] = {
                "admin_id": session.impersonated_by,
                "admin_username": admin_user.username if admin_user else "unknown",
            }

    return {
        "total_sessions": len(health_data),
        "sessions": health_data
    }


# ==================== Admin Impersonate ====================

# Track which lab the admin is currently impersonating.
# Stored in a shared JSON file so all uvicorn workers see the same state.
import json as _json

_IMPERSONATION_FILE = os.path.join(
    run_state_dir(), "admin-impersonation.json"
)


def _read_impersonation_store() -> dict:
    """Read the shared impersonation state (worker-safe)."""
    try:
        with open_locked(_IMPERSONATION_FILE, "r") as f:
            return _json.load(f)
    except (FileNotFoundError, _json.JSONDecodeError):
        return {}


def _write_impersonation_store(data: dict):
    """Write the shared impersonation state (worker-safe)."""
    with open_locked(_IMPERSONATION_FILE, "w") as f:
        _json.dump(data, f)


class _AdminImpersonation:
    """Dict-like wrapper backed by a shared file for multi-worker support."""

    def get(self, admin_id: int):
        store = _read_impersonation_store()
        return store.get(str(admin_id))

    def __setitem__(self, admin_id: int, value: dict):
        store = _read_impersonation_store()
        store[str(admin_id)] = value
        _write_impersonation_store(store)

    def __delitem__(self, admin_id: int):
        store = _read_impersonation_store()
        store.pop(str(admin_id), None)
        _write_impersonation_store(store)

    def __contains__(self, admin_id: int):
        store = _read_impersonation_store()
        return str(admin_id) in store


_admin_impersonation = _AdminImpersonation()


# NOTE: Literal routes (/disconnect, /status, /launch) MUST be defined
# BEFORE the parameterized route (/{session_id}) so FastAPI matches them first.

@router.post("/impersonate/disconnect")
def disconnect_impersonation(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Disconnect admin's RangeBox from any impersonated student lab network."""
    prev = _admin_impersonation.get(admin.id)
    if not prev:
        return {"message": "Not currently impersonating any session"}

    try:
        docker_manager.unbridge_standalone_rangebox_from_lab(
            admin.id, prev["lab_slug"], prev["user_id"]
        )
    except Exception as e:
        logger.warning(f"Error disconnecting impersonation: {e}")

    del _admin_impersonation[admin.id]
    return {"message": f"Disconnected from {prev['username']}'s lab network"}


@router.get("/impersonate/status")
def impersonation_status(
    admin: User = Depends(get_current_admin_user),
):
    """Check if admin is currently impersonating a student session."""
    prev = _admin_impersonation.get(admin.id)
    if not prev:
        return {"active": False}
    return {"active": True, **prev}


@router.post("/impersonate/launch")
@limiter.limit("10/minute")
async def impersonate_launch_lab(
    body: ImpersonateLaunchRequest,
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """
    Launch a lab AS a specific student, even if they aren't logged in.
    Creates a session under the student's user_id with their subnet,
    marks it as admin-initiated, and bridges the admin's RangeBox.
    """
    import asyncio

    target_user_id = body.user_id
    lab_slug = body.lab_slug

    # Validate target user
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Validate lab
    lab = db.query(Lab).filter(Lab.slug == lab_slug).first()
    if not lab:
        raise HTTPException(status_code=404, detail=f"Lab '{lab_slug}' not found")

    # Check if target user already has an active session
    existing = db.query(LabSession).filter(
        LabSession.user_id == target_user_id,
        LabSession.status.in_(["starting", "running"]),
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"{target_user.username} already has an active session ({existing.lab.name}). "
                   f"Stop it first or use the Impersonate button on their existing session."
        )

    # Create session under the student's user_id, but marked as admin-initiated
    session = LabSession(
        user_id=target_user_id,
        lab_id=lab.id,
        status="starting",
        is_diagnostic=False,
        rangebox_enabled=False,
        impersonated_by=admin.id,
        started_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=2),
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    try:
        compose_content = (lab.compose_file or "").strip()
        hostname_entries = []
        if lab.hostnames:
            try:
                parsed = _json.loads(lab.hostnames)
                if isinstance(parsed, list):
                    hostname_entries = parsed
            except (TypeError, ValueError):
                pass

        if compose_content:
            # Lab has containers — start them
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: docker_manager.create_lab_environment(
                    user_id=target_user_id,
                    lab_slug=lab_slug,
                    compose_content=compose_content,
                    hostname_entries=hostname_entries,
                )
            )
            second_octet, third_octet = get_subnet_id(target_user_id, lab_slug)
            session.status = "running"
            session.network_id = result.get("network_id", f"lab_{target_user_id}_{lab_slug}")
            session.network_subnet = result.get("subnet", f"10.{second_octet}.{third_octet}.0/24")
        else:
            # Lab has no compose file.
            # Create a session record but skip container creation.
            second_octet, third_octet = get_subnet_id(target_user_id, lab_slug)
            session.status = "running"
            session.network_id = f"lab_{target_user_id}_{lab_slug}"
            session.network_subnet = f"10.{second_octet}.{third_octet}.0/24"

        db.commit()

        # Bridge admin's standalone RangeBox to the student's lab network
        bridged = False
        if compose_content:
            try:
                await loop.run_in_executor(
                    None,
                    docker_manager.bridge_standalone_rangebox_to_lab,
                    admin.id,
                    lab_slug,
                    target_user_id,
                )
                bridged = True
                _admin_impersonation[admin.id] = {
                    "user_id": target_user_id,
                    "lab_slug": lab_slug,
                    "username": target_user.username,
                }
            except Exception as e:
                logger.warning(f"Could not bridge admin RangeBox: {e}")

        # Log activity — clearly shows admin initiated this
        log_activity(
            db, EventTypes.LAB_STARTED,
            actor_id=admin.id,
            target_type="lab",
            target_id=lab.id,
            target_label=lab.name,
            detail={
                "source": "admin_impersonation",
                "admin_id": admin.id,
                "admin_username": admin.username,
                "target_user_id": target_user_id,
                "target_username": target_user.username,
                "has_containers": bool(compose_content),
            },
        )

        logger.info(
            f"Admin {admin.username} launched lab {lab_slug} as user "
            f"{target_user.username} (id={target_user_id}), bridged={bridged}, "
            f"has_compose={bool(compose_content)}"
        )

        note = ""
        if not compose_content:
            note = "This lab has no containers (shared target). Session created for tracking only."
        elif bridged:
            note = "Open your RangeBox to access the lab."
        else:
            note = "Launch a standalone RangeBox first, then use the Impersonate button."

        return {
            "message": f"Lab started as {target_user.username}",
            "session_id": session.id,
            "lab_slug": lab_slug,
            "network_subnet": session.network_subnet,
            "bridged": bridged,
            "note": note,
        }

    except Exception as e:
        session.status = "error"
        db.commit()
        logger.error(f"Admin impersonate launch failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start lab: {str(e)}")


@router.post("/impersonate/{session_id}")
def impersonate_session(
    session_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """
    Bridge the admin's standalone RangeBox to a student's lab network.
    Auto-disconnects from any previous impersonation.
    """
    # Look up the target session
    session = db.query(LabSession).filter(
        LabSession.id == session_id,
        LabSession.status == "running",
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    lab = session.lab
    target_user_id = session.user_id
    target_user = session.user

    # Auto-disconnect from previous impersonation
    prev = _admin_impersonation.get(admin.id)
    if prev:
        try:
            docker_manager.unbridge_standalone_rangebox_from_lab(
                admin.id, prev["lab_slug"], prev["user_id"]
            )
            logger.info(f"Admin {admin.username} disconnected from previous impersonation "
                        f"(user {prev['user_id']}, lab {prev['lab_slug']})")
        except Exception as e:
            logger.warning(f"Failed to disconnect previous impersonation: {e}")
        del _admin_impersonation[admin.id]

    # Bridge admin's standalone RangeBox to the student's lab network
    try:
        docker_manager.bridge_standalone_rangebox_to_lab(
            admin.id, lab.slug, target_user_id
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to bridge RangeBox: {str(e)}. "
                   f"Make sure you have a standalone RangeBox running first.",
        )

    _admin_impersonation[admin.id] = {
        "user_id": target_user_id,
        "lab_slug": lab.slug,
        "username": target_user.username if target_user else "unknown",
    }

    logger.info(f"Admin {admin.username} impersonating user {target_user_id} "
                f"on lab {lab.slug}")

    return {
        "message": f"Connected to {target_user.username}'s lab network",
        "lab_slug": lab.slug,
        "target_user": target_user.username if target_user else "unknown",
        "network": session.network_subnet,
    }


# ==================== VPN Management ====================


def _format_handshake(value) -> str:
    """Format a handshake timestamp for display.
    Accepts ISO 8601 string, unix timestamp (int/float), or None."""
    if not value:
        return ""
    try:
        if isinstance(value, str):
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        elif isinstance(value, (int, float)):
            if value == 0:
                return ""
            dt = datetime.fromtimestamp(value, tz=timezone.utc)
        else:
            return ""
        now = datetime.now(timezone.utc)
        delta = now - dt
        seconds = int(delta.total_seconds())
        if seconds < 0:
            return "just now"
        if seconds < 60:
            return f"{seconds}s ago"
        if seconds < 3600:
            return f"{seconds // 60}m ago"
        if seconds < 86400:
            return f"{seconds // 3600}h ago"
        return f"{seconds // 86400}d ago"
    except (ValueError, TypeError, OSError):
        return str(value)


def _format_bytes(value) -> str:
    """Format byte count for human-readable display."""
    if value is None:
        return ""
    try:
        b = int(value)
    except (ValueError, TypeError):
        return ""
    if b == 0:
        return "0 B"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(b) < 1024:
            if unit == "B":
                return f"{b} {unit}"
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} PB"


@router.get("/vpn/peers")
def list_vpn_peers(
    page: int | None = Query(None, ge=1),
    per_page: int | None = Query(None, ge=1, le=200),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """List all VPN peers from Peer Manager - returns empty list if API unavailable.

    Each peer is annotated with a `health` field:
      - 'ok': peer is registered correctly
      - 'no_allowed_ips': peer exists but allowed_ips is empty/(none) — WG drops all its traffic
      - 'duplicate_for_ip': another peer (not this one) holds the IP the DB expects for its user
      - 'orphan_no_db': peer is registered on WG but has no matching DB row
    """
    try:
        peers = wireguard_manager.list_peers()

        # If API is unavailable, return empty list instead of error
        if not peers:
            logger.debug("Peer Manager API unavailable, returning empty peer list")
            if page is None and per_page is None:
                return {"peers": []}
            page, per_page = normalize_page(page, per_page)
            return {"peers": [], **page_meta(0, page, per_page)}

        # Build lookups so we can detect peers that occupy a slot the DB
        # believes belongs to a different key (stale duplicate)
        all_configs = (
            db.query(WireGuardConfig)
            .options(joinedload(WireGuardConfig.user))
            .all()
        )
        ip_to_db = {f"{c.client_ip}/32": (c.public_key, c.user_id) for c in all_configs}
        pubkey_to_db = {c.public_key: c for c in all_configs}

        # Enrich with user info from database
        enriched_peers = []
        for peer in peers:
            public_key = peer.get("public_key")
            if not public_key:
                continue

            # Normalize public key (trim whitespace)
            public_key = public_key.strip()
            allowed_ips = (peer.get("allowed_ips") or "").strip()
            is_labs_server = public_key == settings.WG_SERVER_PUBLIC_KEY

            wg_config = pubkey_to_db.get(public_key)

            user_info = None
            if wg_config:
                user = wg_config.user
                user_info = {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email
                }
            else:
                logger.debug(f"Unmatched peer: public_key={public_key[:30]}..., allowed_ips={allowed_ips}")

            # Detect health problems (skip the labs server itself)
            health = "ok"
            health_detail = None
            repair_user_id = None
            if not is_labs_server:
                if allowed_ips in ("", "(none)"):
                    health = "no_allowed_ips"
                    health_detail = "WireGuard drops all traffic from this peer until allowed_ips is set."
                    if wg_config:
                        repair_user_id = wg_config.user_id
                elif wg_config is None:
                    db_owner = ip_to_db.get(allowed_ips)
                    if db_owner and db_owner[0] != public_key:
                        health = "duplicate_for_ip"
                        health_detail = f"Conflicts with the registered peer for user {db_owner[1]}; remove this row or repair the user."
                        repair_user_id = db_owner[1]
                    else:
                        health = "orphan_no_db"
                        health_detail = "No matching VPN config in the database."

            # Map Peer Manager field names to what the frontend expects
            # and format values for display
            last_hs = peer.get("last_handshake_time") or peer.get("last_handshake")
            rx = peer.get("rx_bytes")
            tx = peer.get("tx_bytes")

            enriched_peers.append({
                **peer,
                "public_key": public_key,
                "user": user_info,
                "is_labs_server": is_labs_server,
                "latest_handshake": _format_handshake(last_hs),
                "last_handshake_raw": last_hs,
                "transfer_rx": _format_bytes(rx),
                "transfer_tx": _format_bytes(tx),
                "health": health,
                "health_detail": health_detail,
                "repair_user_id": repair_user_id,
            })

        if page is None and per_page is None:
            return {"peers": enriched_peers}

        page, per_page = normalize_page(page, per_page)
        total = len(enriched_peers)
        start = (page - 1) * per_page
        return {
            "peers": enriched_peers[start:start + per_page],
            **page_meta(total, page, per_page),
        }
    except Exception as e:
        logger.warning(f"Failed to list VPN peers: {e}, returning empty list")
        # Return empty list instead of error to prevent UI blocking
        if page is None and per_page is None:
            return {"peers": []}
        page, per_page = normalize_page(page, per_page)
        return {"peers": [], **page_meta(0, page, per_page)}


@router.post("/vpn/peers/{user_id}/repair")
def repair_vpn_peer(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Re-assert WireGuard registration for a user from DB truth.

    Removes any peer on the WG server whose public key matches the DB row OR
    whose allowed_ips matches the DB client_ip (catches stale duplicates), then
    re-adds the DB peer with the correct allowed_ips. Use this when a user can
    handshake but their traffic is dropped (allowed_ips=(none)) or when a stale
    duplicate has stolen their IP slot.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    wg_config = db.query(WireGuardConfig).filter(WireGuardConfig.user_id == user_id).first()
    if not wg_config:
        raise HTTPException(status_code=404, detail="User has no VPN config")

    db_pubkey = wg_config.public_key
    db_allowed = f"{wg_config.client_ip}/32"

    peers = wireguard_manager.list_peers()
    if peers is None:
        raise HTTPException(status_code=502, detail="Peer Manager API unavailable")

    removed = []
    for p in peers:
        pk = (p.get("public_key") or "").strip()
        ips = (p.get("allowed_ips") or "").strip()
        if pk == settings.WG_SERVER_PUBLIC_KEY:
            continue
        if pk == db_pubkey or ips == db_allowed:
            try:
                if wireguard_manager.remove_peer(pk):
                    removed.append(pk[:20] + "...")
            except Exception as e:
                logger.warning(f"Failed to remove peer {pk[:20]}... during repair: {e}")

    added = wireguard_manager.add_peer(db_pubkey, wg_config.client_ip)
    if not added:
        raise HTTPException(status_code=500, detail="Removed conflicting peers but failed to re-add the DB peer")

    user.vpn_registered = True
    db.commit()

    return {
        "message": f"Repaired VPN peer for {user.username}",
        "removed_peers": removed,
        "registered_pubkey": db_pubkey[:20] + "...",
        "client_ip": wg_config.client_ip,
    }


@router.get("/vpn/status")
def vpn_sync_status(
    page: int | None = Query(None, ge=1),
    per_page: int | None = Query(None, ge=1, le=200),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Get VPN sync status - compare DB to Peer Manager."""
    # Get all users with WireGuard configs
    wg_configs = db.query(WireGuardConfig).all()
    
    # Get peers from Peer Manager
    peers = wireguard_manager.list_peers() or []
    peer_keys = {p.get("public_key", "").strip() for p in peers}
    
    registered = []
    unregistered = []
    
    for config in wg_configs:
        user = config.user
        info = {
            "user_id": user.id,
            "username": user.username,
            "client_ip": config.client_ip,
            "public_key": config.public_key[:20] + "...",
            "vpn_registered_db": user.vpn_registered
        }
        
        if config.public_key in peer_keys:
            registered.append(info)
        else:
            unregistered.append(info)
    
    response = {
        "registered_count": len(registered),
        "unregistered_count": len(unregistered),
        "registered": registered,
        "unregistered": unregistered,
    }
    if page is None and per_page is None:
        return response

    page, per_page = normalize_page(page, per_page)
    start = (page - 1) * per_page
    return {
        **response,
        "registered": registered[start:start + per_page],
        "unregistered": unregistered[start:start + per_page],
        "page": page,
        "per_page": per_page,
        "registered_pages": page_meta(len(registered), page, per_page)["pages"],
        "unregistered_pages": page_meta(len(unregistered), page, per_page)["pages"],
    }


@router.post("/vpn/sync")
def sync_vpn_peers(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Sync all user VPN configs to Peer Manager"""
    wg_configs = db.query(WireGuardConfig).all()
    
    synced = 0
    failed = 0
    
    for config in wg_configs:
        user = config.user
        if not user.is_approved or not user.is_active or user.is_locked:
            continue
        
        try:
            success = wireguard_manager.sync_peer(config.public_key, config.client_ip)
            if success:
                user.vpn_registered = True
                synced += 1
            else:
                failed += 1
        except Exception as e:
            logger.error(f"Failed to sync peer for {user.username}: {e}")
            failed += 1
    
    db.commit()
    
    return {
        "message": f"Synced {synced} peers, {failed} failed",
        "synced": synced,
        "failed": failed
    }


@router.post("/vpn/register/{user_id}")
def register_vpn_peer(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Manually register a user's VPN peer with Peer Manager"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    wg_config = db.query(WireGuardConfig).filter(WireGuardConfig.user_id == user_id).first()
    if not wg_config:
        raise HTTPException(status_code=404, detail="User has no VPN config - they need to download it first")
    
    try:
        success = wireguard_manager.add_peer(wg_config.public_key, wg_config.client_ip)
        if success:
            user.vpn_registered = True
            db.commit()
            return {"message": f"VPN peer registered for {user.username}"}
        else:
            raise HTTPException(status_code=500, detail="Failed to register peer")
    except Exception:
        logger.exception("Failed to register VPN peer")
        raise HTTPException(status_code=500, detail="Could not register the VPN peer")


@router.delete("/vpn/peer/{user_id}")
def remove_vpn_peer(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("VPN peer removal")
    ),
):
    """Remove a user's VPN peer from Peer Manager"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    wg_config = db.query(WireGuardConfig).filter(WireGuardConfig.user_id == user_id).first()
    if not wg_config:
        raise HTTPException(status_code=404, detail="User has no VPN config")
    
    try:
        success = wireguard_manager.remove_peer(wg_config.public_key)
        if success:
            user.vpn_registered = False
            db.commit()
            return {"message": f"VPN peer removed for {user.username}"}
        else:
            raise HTTPException(status_code=500, detail="Failed to remove peer")
    except Exception:
        logger.exception("Failed to remove VPN peer")
        raise HTTPException(status_code=500, detail="Could not remove the VPN peer")


@router.delete("/vpn/peer-by-key/{public_key:path}")
def remove_vpn_peer_by_key(
    public_key: str,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("VPN peer removal")
    ),
):
    """Remove a VPN peer from Peer Manager by public key (for unknown peers)"""
    import urllib.parse
    # URL decode the public key
    public_key = urllib.parse.unquote(public_key)
    
    # Don't allow removing the server's own key
    if public_key == settings.WG_SERVER_PUBLIC_KEY:
        raise HTTPException(status_code=400, detail="Cannot remove the WireGuard server peer")
    
    try:
        success = wireguard_manager.remove_peer(public_key)
        if success:
            # Also update database if this peer belongs to a user
            wg_config = db.query(WireGuardConfig).filter(
                WireGuardConfig.public_key == public_key
            ).first()
            if wg_config:
                wg_config.user.vpn_registered = False
                db.commit()
            return {"message": "VPN peer removed successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to remove peer")
    except Exception:
        logger.exception("Failed to remove VPN peer")
        raise HTTPException(status_code=500, detail="Could not remove the VPN peer")


# ==================== Container Management ====================

@router.post("/containers/cleanup-orphaned")
def cleanup_orphaned_containers(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Clean up orphaned lab containers that aren't associated with active sessions"""
    try:
        removed_count = docker_manager.cleanup_orphaned_containers()
        log_admin_action(
            action=AuditActions.CLEANUP_ORPHANED_CONTAINERS,
            admin_user_id=admin.id,
            admin_username=admin.username,
            target_type="containers",
            target_id=None,
            details={"removed_count": removed_count}
        )
        return {
            "message": f"Cleaned up {removed_count} orphaned containers",
            "removed_count": removed_count
        }
    except Exception:
        logger.exception("Failed to clean up orphaned containers")
        raise HTTPException(
            status_code=500,
            detail="Could not clean up orphaned containers",
        )


# ==================== Docker Disk Management ====================

@router.get("/docker/disk-usage")
def get_docker_disk_usage(
    admin: User = Depends(get_current_admin_user)
):
    """Return Docker disk usage broken down by images, containers, build cache, and volumes."""
    result = docker_manager.get_disk_usage()
    if "error" in result:
        raise HTTPException(status_code=500, detail="Docker disk usage is unavailable.")
    try:
        import shutil

        host = shutil.disk_usage("/labs")
        result["host_disk"] = {
            "total_bytes": host.total,
            "used_bytes": host.used,
            "free_bytes": host.free,
            "used_percent": round(host.used / host.total * 100) if host.total else 0,
        }
    except OSError:
        pass
    return result


@router.get("/labs/{lab_id}/images")
def get_lab_images(
    lab_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """List cached Docker images for a specific exercise."""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Exercise not found")

    images = docker_manager.get_lab_images(lab.slug)
    total_bytes = sum(i["size_bytes"] for i in images)
    return {
        "lab_id": lab_id,
        "slug": lab.slug,
        "images": images,
        "total_bytes": total_bytes,
    }


@router.delete("/labs/{lab_id}/images")
@limiter.limit("10/minute")
def delete_lab_images(
    request: Request,
    lab_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Delete cached Docker images for a specific exercise.

    The exercise will rebuild its images on the next student launch.
    """
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Exercise not found")

    # Check that no active sessions are using this exercise
    active = db.query(LabSession).filter(
        LabSession.lab_id == lab_id,
        LabSession.status == "running"
    ).count()
    if active > 0:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot delete images while {active} active session(s) are using this exercise"
        )

    result = docker_manager.delete_lab_images(lab.slug)

    log_admin_action(
        action=AuditActions.LAB_IMAGE_DELETED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="lab",
        target_id=lab.id,
        target_identifier=lab.slug,
        ip_address=request.client.host if request.client else None,
        details={
            "images_removed": result["removed"],
            "bytes_freed": result["bytes_freed"],
        }
    )

    return {
        "message": f"Deleted {result['removed']} cached image(s) for {lab.name}",
        "images_removed": result["removed"],
        "bytes_freed": result["bytes_freed"],
        "errors": result.get("errors"),
    }


@router.post("/docker/prune-images")
@limiter.limit("2/minute")
def prune_all_images(
    request: Request,
    confirm: bool = False,
    admin: User = Depends(get_current_admin_user)
):
    """Remove dangling images and superseded digest tags.

    ``:latest`` tags, ``pre-*`` rollback tags, and images referenced by a
    container are kept. The caller must pass ``confirm=true`` because the
    action is destructive and cannot be undone.
    """
    if not confirm:
        raise HTTPException(
            status_code=400,
            detail=(
                "Pass confirm=true to prune. This removes dangling images and "
                "superseded digest tags; :latest and pre-* tags are kept."
            ),
        )

    result = docker_manager.prune_all_images()
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    log_admin_action(
        action=AuditActions.IMAGES_PRUNED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="docker",
        target_id=None,
        ip_address=request.client.host if request.client else None,
        details=result
    )

    return {
        "message": (
            f"Removed {result['images_removed']} image(s), freed "
            f"{_format_bytes(result['bytes_freed'])}; kept "
            f"{result.get('preserved', 0)} pinned image(s)"
        ),
        **result,
    }


@router.post("/docker/prune-build-cache")
@limiter.limit("2/minute")
def prune_build_cache(
    request: Request,
    admin: User = Depends(get_current_admin_user)
):
    """Remove Docker build cache to free disk space.

    Future image builds will take longer as layers must be rebuilt from scratch.
    """
    result = docker_manager.prune_build_cache()
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    log_admin_action(
        action=AuditActions.BUILD_CACHE_PRUNED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="docker",
        target_id=None,
        ip_address=request.client.host if request.client else None,
        details=result
    )

    return {
        "message": f"Pruned {result['cache_entries_removed']} cache entries, freed {_format_bytes(result['bytes_freed'])}",
        **result,
    }


def _format_bytes(n: int) -> str:
    """Format byte count as a human-readable string."""
    if n >= 1_073_741_824:
        return f"{n / 1_073_741_824:.1f} GB"
    if n >= 1_048_576:
        return f"{n / 1_048_576:.1f} MB"
    if n >= 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n} B"


def _download_filename(name: str) -> str:
    """Keep a download filename inside a quoted Content-Disposition value."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", name or "exercise-export.zip")
    return cleaned or "exercise-export.zip"


@router.get("/data-labels/policy")
def get_data_label_policy(
    role: str | None = Query(None),
    path: str | None = Query(None),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Return the effective label scheme, RBAC map, and export ceilings.

    Use ``role`` and ``path`` to preview a decision before enabling
    enforcement. Invalid custom JSON is returned as a warning; the built-in
    scheme stays active until the setting is corrected.
    """
    return data_labels.policy_summary(db, role=role, path=path)


@router.get("/labs/{lab_id}/export")
def export_exercise(
    request: Request,
    lab_id: int,
    include_flag: bool = Query(False),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Download an exercise as a reusable authoring ZIP.

    The flag is replaced with a placeholder unless ``include_flag=true`` is
    explicitly requested for a trusted backup.
    """
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Exercise not found")
    try:
        contents, filename = exercise_transfer.export_lab_zip(
            db, lab, include_flag=include_flag
        )
    except exercise_transfer.ExerciseTransferError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)

    log_admin_action(
        action=AuditActions.LAB_EXPORTED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="lab",
        target_id=lab.id,
        target_identifier=lab.slug,
        details={"include_flag": include_flag, "bytes": len(contents)},
        ip_address=request.client.host if request.client else None,
    )
    return Response(
        content=contents,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{_download_filename(filename)}"',
            "Cache-Control": "no-store",
        },
    )


@router.post("/labs/import", status_code=201)
def import_exercise(
    request: Request,
    file: UploadFile = File(...),
    track: str = Form(...),
    level_id: int = Form(...),
    name: str | None = Form(None),
    flag: str | None = Form(None),
    reuse_flag: bool = Form(False),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Import an exercise ZIP as a draft under a selected track and level.

    If ``flag`` is blank, a new flag is generated and returned once in the
    response. The imported exercise is never published automatically.
    """
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Upload must be a .zip file.")
    contents = file.file.read(exercise_transfer.MAX_IMPORT_BYTES + 1)
    if len(contents) > exercise_transfer.MAX_IMPORT_BYTES:
        raise HTTPException(
            status_code=413,
            detail=(
                "ZIP too large (limit "
                f"{exercise_transfer.MAX_IMPORT_BYTES // (1024 * 1024)} MB)."
            ),
        )
    try:
        result = exercise_transfer.import_lab_zip(
            db,
            user_id=admin.id,
            contents=contents,
            track_slug=track,
            level_id=level_id,
            name_override=name,
            flag=flag,
            reuse_flag=reuse_flag,
        )
    except exercise_transfer.ExerciseTransferError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)

    log_admin_action(
        action=AuditActions.LAB_IMPORTED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="lab",
        target_id=result["id"],
        target_identifier=result["slug"],
        details={"file_count": result["file_count"], "draft": True},
        ip_address=request.client.host if request.client else None,
    )
    message = (
        f"Exercise '{result['name']}' imported as a draft. "
        "Review it before publishing."
    )
    if result["generated_flag"]:
        message += (
            " A new flag was generated; store it now because it is shown only "
            "in this response."
        )
    return {"message": message, **result}


# ==================== Statistics ====================

@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
):
    """Get platform or institution statistics."""
    users_q = _scope_users(db.query(User), admin)
    total_users = users_q.count()
    pending_users = _scope_users(
        db.query(User).filter(User.is_approved == False, User.is_active == True),
        admin,
    ).count()
    locked_users = _scope_users(
        db.query(User).filter(User.is_locked == True), admin
    ).count()
    labs_q = db.query(LabSession).filter(LabSession.status == "running")
    if not _platform_admin(admin):
        labs_q = labs_q.filter(LabSession.institution_id == admin.institution_id)
    active_labs = labs_q.count()

    # Get live peer count from Peer Manager; fall back to DB count if API unavailable
    peers = wireguard_manager.list_peers()
    if peers is not None:
        # Exclude the lab server's own WireGuard peer from the count
        vpn_registered = sum(
            1 for p in peers
            if p.get("public_key", "").strip() != settings.WG_SERVER_PUBLIC_KEY
        )
    else:
        vpn_registered = _scope_users(
            db.query(User).filter(User.vpn_registered == True), admin
        ).count()

    return {
        "total_users": total_users,
        "pending_users": pending_users,
        "locked_users": locked_users,
        "active_labs": active_labs,
        "vpn_registered": vpn_registered
    }


# ==================== Lab Creation & Flag Management ====================

@router.post("/labs")
@limiter.limit("10/minute")
def create_lab(
    request: Request,
    payload: LabCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Create a new lab from the web UI."""
    import yaml as yaml_lib
    import hashlib
    import json

    # If lab_yaml is provided, parse it and use values as defaults
    lab_data = {}
    if payload.lab_yaml:
        try:
            lab_data = yaml_lib.safe_load(payload.lab_yaml) or {}
        except yaml_lib.YAMLError as e:
            raise HTTPException(status_code=400, detail=f"Invalid Lab YAML: {e}")

    # Form fields override parsed YAML values (if both provided, form wins)
    name = payload.name or lab_data.get('title') or lab_data.get('name', '')
    slug = payload.slug or lab_data.get('slug', '')
    if not name or not slug:
        raise HTTPException(status_code=400, detail="Title/name and slug are required")

    existing = db.query(Lab).filter(Lab.slug == slug).first()
    if existing:
        raise api_error(400, "lab_slug_taken", "Lab slug already exists")

    description = payload.description or lab_data.get('description')
    scenario = payload.scenario or lab_data.get('scenario')
    difficulty = lab_data.get('difficulty', payload.difficulty) if lab_data else payload.difficulty
    category = lab_data.get('category', payload.category) if lab_data else payload.category
    duration_minutes = lab_data.get(
        'estimated_time', lab_data.get('duration_minutes', payload.duration_minutes)
    ) if lab_data else payload.duration_minutes
    compose_file = payload.compose_file

    # Validate compose YAML if provided. Parse and run the same topology
    # guard used at spawn time, so an instructor gets the rejection now.
    if compose_file:
        try:
            compose_data = yaml_lib.safe_load(compose_file)
        except yaml_lib.YAMLError as e:
            raise HTTPException(status_code=400, detail=f"Invalid compose YAML: {e}")
        try:
            validate_lab_compose(
                compose_data or {},
                getattr(payload, "slug", None) or name or "new-lab",
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Unsafe lab compose: {e}")

    # JSON-encode array fields (from YAML or form)
    learning_outcomes = (
        lab_data.get('learning_outcomes') or lab_data.get('objectives')
    )
    objectives = payload.objectives or (
        json.dumps(learning_outcomes) if learning_outcomes else None
    )
    prerequisites_val = payload.prerequisites or (
        json.dumps(lab_data.get('prerequisites', []))
        if lab_data.get('prerequisites') else None
    )
    mapped_skills_val = payload.mapped_skills or (
        json.dumps(lab_data.get('mapped_skills', []))
        if lab_data.get('mapped_skills') else None
    )
    assessment_criteria_val = payload.assessment_criteria or (
        json.dumps(lab_data.get('assessment_criteria', []))
        if lab_data.get('assessment_criteria') else None
    )
    mitre_attack_val = payload.mitre_attack or (
        json.dumps(lab_data.get('mitre_attack', []))
        if lab_data.get('mitre_attack') else None
    )
    hints = payload.hints or (json.dumps(lab_data['hints']) if lab_data.get('hints') else None)
    merged_tools = lab_tools.tools_for_slug(slug, lab_data)
    tools = payload.tools or (json.dumps(merged_tools) if merged_tools else None)
    hostnames_val = payload.hostnames or (json.dumps(lab_data['hostnames']) if lab_data.get('hostnames') else None)

    # Hash flag
    flag = payload.flag or lab_data.get('flag', '')
    flag_hash = hashlib.sha256(flag.encode()).hexdigest() if flag else None

    # Visibility
    valid_vis = ('draft', 'course', 'public')
    visibility = payload.visibility or lab_data.get('visibility', 'public')
    if visibility not in valid_vis:
        visibility = 'public'

    # Auto-generate scenario brief from scenario
    scenario_brief = None
    if scenario:
        scenario_brief = scenario[:150] + "..." if len(scenario) > 150 else scenario

    # Place new labs after the existing ones in the level. Writing 0 here used
    # to tie the new lab with the first lab in the level, which made sequential
    # unlocking order depend on database row order.
    max_order = db.query(func.max(Lab.sort_order)).filter(
        Lab.level_id == payload.level_id
    ).scalar()
    next_order = (max_order if max_order is not None else 0) + 1

    chapter_id = chapter_id_for_workbook(lab_data.get("workbook"))
    framework = resolve_framework(slug, chapter_id, lab_data)

    if payload.nice:
        missing = nice_framework.validate_selections(db, payload.nice)
        if missing:
            raise HTTPException(
                status_code=400,
                detail="Unknown or inactive NICE components: " + ", ".join(missing),
            )

    lab = Lab(
        name=name,
        slug=slug,
        description=description,
        scenario=scenario,
        scenario_brief=scenario_brief,
        difficulty=difficulty,
        category=category,
        duration_minutes=duration_minutes,
        level_id=payload.level_id,
        compose_file=compose_file,
        objectives=objectives,
        prerequisites=prerequisites_val,
        mapped_skills=mapped_skills_val,
        assessment_criteria=assessment_criteria_val,
        mitre_attack=mitre_attack_val,
        hints=hints,
        tools=tools,
        hostnames=hostnames_val,
        flag_hash=flag_hash,
        visibility=visibility,
        is_active=True,
        sort_order=next_order,
        content_version=lab_data.get("content_version"),
        chapter_id=chapter_id,
        primary_competency=framework["primary_competency"],
        framework_refs=json.dumps(framework["framework_refs"]),
        measurable_outcome=framework["measurable_outcome"],
    )
    db.add(lab)
    db.commit()
    db.refresh(lab)

    if payload.nice:
        nice_framework.set_lab_mappings(
            db,
            lab_id=lab.id,
            selections=payload.nice,
            created_by_id=admin.id,
        )

    log_admin_action(
        action=AuditActions.LAB_CREATED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="lab",
        target_id=lab.id,
        target_identifier=lab.slug,
        details={"name": lab.name, "slug": lab.slug},
        ip_address=request.client.host if request.client else None
    )

    return {"message": f"Lab '{lab.name}' created", "id": lab.id}


@router.put("/labs/{lab_id}/compose")
def update_lab_compose(
    lab_id: int,
    payload: ComposeUpdateRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Update a lab's docker-compose file content."""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")

    compose_content = payload.compose_file
    if compose_content:
        import yaml
        try:
            compose_data = yaml.safe_load(compose_content)
        except yaml.YAMLError as e:
            raise HTTPException(status_code=400, detail=f"Invalid YAML: {e}")
        try:
            validate_lab_compose(compose_data or {}, lab.slug)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Unsafe lab compose: {e}")

    lab.compose_file = compose_content
    db.commit()
    return {"message": "Compose file updated"}


@router.get("/labs/{lab_id}/details")
def get_lab_details_admin(
    lab_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Return full lab details including compose file and flag status."""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")

    return {
        "id": lab.id,
        "name": lab.name,
        "slug": lab.slug,
        "description": lab.description,
        "scenario": lab.scenario,
        "difficulty": lab.difficulty,
        "category": lab.category,
        "duration_minutes": lab.duration_minutes,
        "compose_file": lab.compose_file,
        "objectives": lab.objectives,
        "hints": lab.hints,
        "tools": lab.tools,
        "hostnames": lab.hostnames,
        "has_flag": bool(lab.flag_hash),
        "is_active": lab.is_active,
        "level_id": lab.level_id,
        "sort_order": lab.sort_order,
        "is_course_exclusive": getattr(lab, 'is_course_exclusive', False),
        "is_course_available": getattr(lab, 'is_course_available', False),
    }


# ==================== Lab Discovery ====================

def _ensure_curriculum_structure(db: Session):
    """Create any missing tracks and levels before scanning labs.

    Older installations can be missing a whole track (for example Digital
    Forensics) even though the lab directories and curriculum definitions are
    present. Scanning exercises should leave the operator with usable labs, not
    a list of "track not found" warnings, so add only the missing structure.
    Existing tracks and levels are never renamed or overwritten.
    """
    from app.scripts.seed_curriculum import EXTRA_LEVELS, TRACKS

    tracks = {track.slug: track for track in db.query(Track).all()}
    levels = {
        (level.track_id, level.level_number)
        for level in db.query(Level).all()
    }
    tracks_created = 0
    levels_created = 0

    for track_data in TRACKS:
        track = tracks.get(track_data["slug"])
        if not track:
            track = Track(
                name=track_data["name"],
                slug=track_data["slug"],
                description=track_data.get("description"),
                icon=track_data.get("icon"),
                color=track_data.get("color"),
                sort_order=track_data.get("sort_order", 0),
                is_active=True,
            )
            db.add(track)
            db.flush()
            tracks[track.slug] = track
            tracks_created += 1

        for level_data in track_data.get("levels", []):
            key = (track.id, level_data["level_number"])
            if key in levels:
                continue
            db.add(Level(
                track_id=track.id,
                level_number=level_data["level_number"],
                name=level_data["name"],
                description=level_data.get("description"),
                sort_order=level_data["level_number"],
            ))
            levels.add(key)
            levels_created += 1

    for level_data in EXTRA_LEVELS:
        track = tracks.get(level_data["track_slug"])
        if not track:
            continue
        key = (track.id, level_data["level_number"])
        if key in levels:
            continue
        db.add(Level(
            track_id=track.id,
            level_number=level_data["level_number"],
            name=level_data["name"],
            description=level_data.get("description"),
            sort_order=level_data["level_number"],
        ))
        levels.add(key)
        levels_created += 1

    if tracks_created or levels_created:
        db.commit()

    return tracks_created, levels_created


@router.post("/labs/discover")
@limiter.limit("5/minute")
def discover_labs(
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Scan the /labs directory for lab.yaml files and sync to database."""
    import os
    import yaml
    import hashlib
    import json

    # Dev-only. On a shared-host / multi-instance setup the /labs dir holds
    # every instance's labs, so a bulk scan would ingest exercises that do not
    # belong to this deployment. Gate it off unless developer tools are on.
    if os.environ.get("OCR_DEV_TOOLS", "1").strip().lower() not in ("1", "true", "yes"):
        raise HTTPException(status_code=403, detail="Exercise discovery is disabled on this deployment.")

    LABS_DIR = "/labs"
    if not os.path.exists(LABS_DIR):
        raise HTTPException(status_code=500, detail="Labs directory not found")

    tracks_created, levels_created = _ensure_curriculum_structure(db)

    # Get all tracks and levels
    tracks = {}
    levels = {}
    for track in db.query(Track).all():
        tracks[track.slug] = track.id
    for level in db.query(Level).all():
        levels[(level.track_id, level.level_number)] = level.id

    created = 0
    updated = 0
    errors = []

    for track_name in os.listdir(LABS_DIR):
        track_path = os.path.join(LABS_DIR, track_name)
        # Skip hidden and underscore-prefixed dirs (_archive, _pending, etc.)
        if not os.path.isdir(track_path) or track_name[:1] in ('.', '_'):
            continue

        for lab_dirname in sorted(os.listdir(track_path)):
            lab_path = os.path.join(track_path, lab_dirname)
            # Underscore prefix (e.g. _archive-*) marks a retired/disabled lab.
            if not os.path.isdir(lab_path) or lab_dirname[:1] in ('.', '_'):
                continue

            yaml_path = os.path.join(lab_path, 'lab.yaml')
            if not os.path.exists(yaml_path):
                continue

            # Parse the same way the discovery script does, so compound track
            # slugs such as beginning-cybersecurity and software-security resolve correctly.
            track_slug, level_num, lab_num = parse_lab_slug(lab_dirname)
            if not track_slug:
                errors.append(f"Cannot parse: {lab_dirname}")
                continue

            track_id = tracks.get(track_slug)
            if not track_id:
                errors.append(f"Track '{track_slug}' not found: {lab_dirname}")
                continue

            level_id = None
            if level_num is not None:
                # Drill labs use level 901/902/... to sort after the base level.
                lookup_level = level_num - 900 if level_num >= 900 else level_num
                level_id = levels.get((track_id, lookup_level))
                if not level_id:
                    errors.append(f"Level {level_num} not found in '{track_slug}': {lab_dirname} (imported with no level)")
                    # Continue anyway with level_id=None — allows course-only labs and assessments
                elif level_num >= 900:
                    lab_num = 100 + lab_num

            try:
                with open(yaml_path, 'r') as f:
                    lab_data = yaml.safe_load(f)
            except Exception as e:
                logger.warning("YAML parse failed for %s: %s", lab_dirname, e)
                errors.append(f"YAML error in {lab_dirname}")
                continue

            # Read docker-compose.yml
            compose_path = os.path.join(lab_path, 'docker-compose.yml')
            compose_content = ""
            if os.path.exists(compose_path):
                try:
                    with open(compose_path, 'r') as f:
                        compose_content = f.read()
                except Exception:
                    pass

            # Hash flag
            flag = lab_data.get('flag', '')
            flag_hash = hashlib.sha256(flag.encode()).hexdigest() if flag else None

            scenario = lab_data.get('scenario', '')
            scenario_brief = lab_data.get('scenario_brief', '')
            if not scenario_brief and scenario:
                scenario_brief = scenario[:150] + '...' if len(scenario) > 150 else scenario

            existing = db.query(Lab).filter(Lab.slug == lab_dirname).first()
            if existing:
                # NOTE: Do NOT overwrite visibility or created_by on existing labs.
                # Those are admin-managed fields, not derived from the filesystem.
                existing.name = lab_data.get('title') or lab_data.get('name', lab_dirname)
                existing.description = lab_data.get('description', '')
                existing.scenario = scenario
                existing.scenario_brief = scenario_brief
                existing.difficulty = lab_data.get('difficulty', 'beginner')
                existing.category = lab_data.get('category', 'general')
                existing.duration_minutes = lab_data.get(
                    'estimated_time', lab_data.get('duration_minutes', 60)
                )
                existing.objectives = json.dumps(
                    lab_data.get('learning_outcomes', lab_data.get('objectives', []))
                )
                existing.prerequisites = json.dumps(lab_data.get('prerequisites', []) or [])
                existing.mapped_skills = json.dumps(lab_data.get('mapped_skills', []) or [])
                existing.assessment_criteria = json.dumps(
                    lab_data.get('assessment_criteria', []) or []
                )
                existing.mitre_attack = json.dumps(
                    lab_data.get('mitre_attack', []) or []
                )
                existing.hints = json.dumps(lab_data.get('hints', []))
                existing.tools = json.dumps(
                    lab_tools.tools_for_slug(lab_dirname, lab_data)
                )
                existing.hostnames = json.dumps(lab_data.get('hostnames', []))
                existing.compose_file = compose_content
                existing.level_id = level_id
                existing.sort_order = lab_num
                if flag_hash:
                    existing.flag_hash = flag_hash
                # Keep the workbook field in step with lab.yaml. If the source
                # removed it, clear the stale link instead of leaving a 404.
                existing.workbook = lab_data.get('workbook') or None
                existing.chapter_id = chapter_id_for_workbook(lab_data.get('workbook'))
                framework = resolve_framework(existing.slug, existing.chapter_id, lab_data)
                existing.primary_competency = framework["primary_competency"]
                existing.framework_refs = json.dumps(framework["framework_refs"])
                existing.measurable_outcome = framework["measurable_outcome"]
                existing.content_version = lab_data.get('content_version') or None
                updated += 1
            else:
                new_lab = Lab(
                    name=lab_data.get('title') or lab_data.get('name', lab_dirname),
                    slug=lab_dirname,
                    description=lab_data.get('description', ''),
                    scenario=scenario,
                    scenario_brief=scenario_brief,
                    difficulty=lab_data.get('difficulty', 'beginner'),
                    category=lab_data.get('category', 'general'),
                    duration_minutes=lab_data.get(
                        'estimated_time', lab_data.get('duration_minutes', 60)
                    ),
                    objectives=json.dumps(
                        lab_data.get('learning_outcomes', lab_data.get('objectives', []))
                    ),
                    prerequisites=json.dumps(lab_data.get('prerequisites', []) or []),
                    mapped_skills=json.dumps(lab_data.get('mapped_skills', []) or []),
                    assessment_criteria=json.dumps(
                        lab_data.get('assessment_criteria', []) or []
                    ),
                    mitre_attack=json.dumps(
                        lab_data.get('mitre_attack', []) or []
                    ),
                    hints=json.dumps(lab_data.get('hints', [])),
                    tools=json.dumps(
            lab_tools.tools_for_slug(lab_dirname, lab_data)
        ),
                    hostnames=json.dumps(lab_data.get('hostnames', [])),
                    flag_hash=flag_hash,
                    compose_file=compose_content,
                    level_id=level_id,
                    sort_order=lab_num,
                    is_active=True,
                    visibility=lab_data.get('visibility', 'public') if lab_data.get('visibility') in ('draft', 'course', 'public') else 'public',
                    created_by=None,
                    workbook=lab_data.get('workbook'),
                    chapter_id=chapter_id_for_workbook(lab_data.get('workbook')),
                    primary_competency=(resolve_framework(lab_dirname, chapter_id_for_workbook(lab_data.get('workbook')), lab_data)["primary_competency"]),
                    framework_refs=json.dumps(resolve_framework(lab_dirname, chapter_id_for_workbook(lab_data.get('workbook')), lab_data)["framework_refs"]),
                    measurable_outcome=(resolve_framework(lab_dirname, chapter_id_for_workbook(lab_data.get('workbook')), lab_data)["measurable_outcome"]),
                    content_version=lab_data.get('content_version'),
                )
                db.add(new_lab)
                created += 1

    db.commit()

    log_admin_action(
        action="LABS_DISCOVERED",
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="labs",
        details={"created": created, "updated": updated, "errors": errors[:10]},
        ip_address=request.client.host if request.client else None
    )

    return {
        "message": f"Discovered {created + updated} labs ({created} new, {updated} updated)",
        "created": created,
        "updated": updated,
        "tracks_created": tracks_created,
        "levels_created": levels_created,
        "errors": errors
    }


# ==================== Activity / Audit Log ====================

@router.get("/system/metrics")
def get_system_metrics(
    hours: int = 24,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Sampled host/platform metrics for the admin System graphs."""
    from app.services import system_metrics

    return system_metrics.history(db, hours)


@router.post("/system/metrics/sample")
def sample_system_metrics(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Take a metrics sample now (the scheduler also samples every minute)."""
    from app.services import system_metrics

    return system_metrics.sample_once()


@router.get("/activity")
def get_activity_log(
    page: int = 1,
    per_page: int = 50,
    event_type: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_institution_admin_user),
):
    """Get paginated activity log with optional event type and date range filters."""
    from app.services.activity import EVENT_LABELS
    from datetime import datetime as dt_cls

    query = db.query(ActivityEvent).order_by(ActivityEvent.created_at.desc())
    if not _platform_admin(admin):
        query = query.join(
            User, ActivityEvent.actor_id == User.id
        ).filter(User.institution_id == admin.institution_id)

    if event_type:
        query = query.filter(ActivityEvent.event_type == event_type)

    if start_date:
        try:
            sd = dt_cls.fromisoformat(start_date.replace('Z', '+00:00')).replace(tzinfo=None)
            query = query.filter(ActivityEvent.created_at >= sd)
        except (ValueError, TypeError):
            pass

    if end_date:
        try:
            ed = dt_cls.fromisoformat(end_date.replace('Z', '+00:00')).replace(tzinfo=None)
            query = query.filter(ActivityEvent.created_at <= ed)
        except (ValueError, TypeError):
            pass

    total = query.count()
    events = query.offset((page - 1) * per_page).limit(per_page).all()

    actor_ids = {e.actor_id for e in events if e.actor_id}
    actors = {}
    if actor_ids:
        actors = {
            row.id: (row.username, row.role)
            for row in db.query(User).filter(User.id.in_(actor_ids)).all()
        }

    result = []
    for e in events:
        actor = actors.get(e.actor_id)
        actor_name = None
        actor_role = None
        if e.actor_id:
            if actor:
                actor_name, actor_role = actor
            else:
                actor_name = f"user#{e.actor_id}"

        result.append({
            "id": e.id,
            "event_type": e.event_type,
            "label": EVENT_LABELS.get(e.event_type, e.event_type),
            "actor_id": e.actor_id,
            "actor_name": actor_name,
            "actor_role": actor_role,
            "target_type": e.target_type,
            "target_id": e.target_id,
            "target_label": (resolve_achievement_label(db, e.target_label) if e.target_type == "achievement" and e.target_label else e.target_label),
            "detail": e.detail,
            "ip_address": e.ip_address,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        })

    return {
        "events": result,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
        "event_types": list(EVENT_LABELS.keys()),
    }


class ActivityClearRequest(BaseModel):
    confirm: str
    all: bool = False
    older_than_days: int | None = None


def _apply_activity_filters(query, event_type, start_date, end_date):
    from datetime import datetime as dt_cls

    if event_type:
        query = query.filter(ActivityEvent.event_type == event_type)
    if start_date:
        try:
            sd = dt_cls.fromisoformat(start_date.replace("Z", "+00:00")).replace(tzinfo=None)
            query = query.filter(ActivityEvent.created_at >= sd)
        except (ValueError, TypeError):
            pass
    if end_date:
        try:
            ed = dt_cls.fromisoformat(end_date.replace("Z", "+00:00")).replace(tzinfo=None)
            query = query.filter(ActivityEvent.created_at <= ed)
        except (ValueError, TypeError):
            pass
    return query


def _activity_export_rows(db: Session, events: list[ActivityEvent]) -> list[dict]:
    from app.services.activity import EVENT_LABELS

    actor_ids = {e.actor_id for e in events if e.actor_id}
    actors = {}
    if actor_ids:
        actors = {
            row.id: (row.username, row.role)
            for row in db.query(User).filter(User.id.in_(actor_ids)).all()
        }

    rows = []
    for e in events:
        actor = actors.get(e.actor_id)
        rows.append({
            "id": e.id,
            "created_at": e.created_at.isoformat() if e.created_at else None,
            "event_type": e.event_type,
            "label": EVENT_LABELS.get(e.event_type, e.event_type),
            "actor_id": e.actor_id,
            "actor_name": actor[0] if actor else (f"user#{e.actor_id}" if e.actor_id else None),
            "actor_role": actor[1] if actor else None,
            "target_type": e.target_type,
            "target_id": e.target_id,
            "target_label": (
                resolve_achievement_label(db, e.target_label)
                if e.target_type == "achievement" and e.target_label
                else e.target_label
            ),
            "detail": e.detail,
            "ip_address": e.ip_address,
        })
    return rows


@router.get("/activity/export")
def export_activity_log(
    request: Request,
    reason: str = Depends(require_export_reason),
    format: str = Query("json", pattern="^(json|csv)$"),
    event_type: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Download the filtered activity log as JSON or CSV.

    This is the archive path: export before clearing so the record survives
    outside the platform. The export itself is audited.
    """
    query = _apply_activity_filters(
        db.query(ActivityEvent).order_by(ActivityEvent.created_at.desc()),
        event_type,
        start_date,
        end_date,
    )
    events = query.limit(50000).all()
    rows = _activity_export_rows(db, events)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")

    if format == "csv":
        fields = [
            "id", "created_at", "event_type", "label", "actor_id", "actor_name",
            "actor_role", "target_type", "target_id", "target_label", "detail",
            "ip_address",
        ]
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: neutralize_cell(row.get(key)) for key in fields
            })
        content = csv_with_labels(buffer.getvalue().encode("utf-8"))
        media_type = "text/csv"
        filename = f"activity-log-{stamp}.csv"
    else:
        content = json.dumps(rows, indent=2, default=str)
        media_type = "application/json"
        filename = f"activity-log-{stamp}.json"

    log_admin_action(
        action=AuditActions.ACTIVITY_LOG_EXPORTED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="activity_log",
        details={
            "reason": reason,
            "format": format,
            "rows": len(rows),
            "event_type": event_type,
            "start_date": start_date,
            "end_date": end_date,
        },
        ip_address=request.client.host if request.client else None,
    )
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )


@router.post("/activity/clear")
def clear_activity_log(
    payload: ActivityClearRequest,
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Delete activity events, either all of them or those older than N days.

    The action is written to the structured audit log and a new
    ``activity_log_cleared`` event is inserted so the activity feed shows that
    the log was cleared rather than looking silently truncated.
    """
    if payload.confirm != "CLEAR":
        raise HTTPException(status_code=400, detail='Type "CLEAR" to confirm.')

    cutoff = None
    query = db.query(ActivityEvent)
    if payload.all:
        pass
    elif payload.older_than_days is not None:
        if payload.older_than_days < 1 or payload.older_than_days > 3650:
            raise HTTPException(
                status_code=400,
                detail="older_than_days must be between 1 and 3650.",
            )
        cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(
            days=payload.older_than_days
        )
        query = query.filter(ActivityEvent.created_at < cutoff)
    else:
        raise HTTPException(
            status_code=400,
            detail="Choose all=true or older_than_days.",
        )

    deleted = query.delete(synchronize_session=False)
    db.commit()

    log_admin_action(
        action=AuditActions.ACTIVITY_LOG_CLEARED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="activity_log",
        details={
            "deleted": deleted,
            "all": payload.all,
            "older_than_days": payload.older_than_days,
            "cutoff": cutoff.isoformat() if cutoff else None,
        },
        ip_address=request.client.host if request.client else None,
    )
    if deleted:
        log_activity(
            db,
            EventTypes.ACTIVITY_LOG_CLEARED,
            actor_id=admin.id,
            target_type="activity",
            target_label=f"Cleared {deleted} events",
            detail={
                "deleted": deleted,
                "all": payload.all,
                "older_than_days": payload.older_than_days,
            },
            ip_address=request.client.host if request.client else None,
        )
    return {"message": f"Cleared {deleted} activity event(s).", "deleted": deleted}


# ==================== Container Logs ====================

@router.get("/sessions/{session_id}/logs")
def get_session_logs(
    session_id: int,
    tail: int = 100,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Get container logs for a lab session."""
    session = db.query(LabSession).filter(LabSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.lab:
        raise HTTPException(status_code=404, detail="Lab not found for session")

    project_name = f"lab_{session.user_id}_{session.lab.slug}"
    logs = {}

    try:
        import docker as docker_lib
        client = docker_lib.from_env()
        containers = client.containers.list(
            all=True,
            filters={"label": f"com.docker.compose.project={project_name}"}
        )

        for container in containers:
            short_name = container.name.replace(f"{project_name}-", "").replace(f"{project_name}_", "")
            try:
                log_output = container.logs(tail=tail, timestamps=True).decode("utf-8", errors="replace")
                logs[short_name] = {
                    "status": container.status,
                    "logs": log_output,
                }
            except Exception as e:
                logs[short_name] = {
                    "status": container.status,
                    "logs": f"Error reading logs: {e}",
                }
    except Exception:
        logger.exception("Failed to read session logs")
        raise HTTPException(status_code=500, detail="Could not read session logs")

    return {
        "session_id": session_id,
        "project": project_name,
        "containers": logs,
    }


# ==================== Database Backup ====================

@router.post("/system/backup")
@limiter.limit("3/minute")
def create_backup(
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Create a database backup (pg_dump)."""
    try:
        result = create_database_backup()
        log_admin_action(
            action="DATABASE_BACKUP",
            admin_user_id=admin.id,
            admin_username=admin.username,
            target_type="database",
            details={
                "file": result["file"],
                "size_bytes": result["size_bytes"],
                "ledger_file": result["ledger_file"],
            },
            ip_address=request.client.host if request.client else None
        )
        return {
            "message": "Backup created successfully",
            **result,
        }
    except RuntimeError:
        logger.exception("Backup failed")
        raise HTTPException(status_code=500, detail="The backup could not be created")
    except Exception:
        logger.exception("Unexpected backup failure")
        raise HTTPException(status_code=500, detail="The backup could not be created")


@router.get("/system/activity-calendar")
def activity_calendar(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Return daily event data for the backup heatmap (last 12 months).

    Each day includes change/backup counts and the latest timestamp for each,
    so the frontend can detect same-day backup-then-change ordering.
    """
    from sqlalchemy import func as sa_func, cast, Date

    one_year_ago = datetime.utcnow() - timedelta(days=365)

    change_types = [
        "user_registered", "user_approved", "course_enrolled",
        "USER_CREATED", "USER_UPDATED", "USER_DELETED",
        "LAB_ACTIVATED", "LAB_DEACTIVATED", "LAB_UPDATED",
        "SETTINGS_UPDATED", "COURSE_CREATED", "COURSE_UPDATED",
        "COURSE_DELETED", "ENROLLMENT_ADDED", "ENROLLMENT_REMOVED",
    ]

    rows = (
        db.query(
            cast(ActivityEvent.created_at, Date).label("day"),
            ActivityEvent.event_type,
            sa_func.count().label("cnt"),
            sa_func.max(ActivityEvent.created_at).label("latest"),
        )
        .filter(ActivityEvent.created_at >= one_year_ago)
        .group_by("day", ActivityEvent.event_type)
        .all()
    )

    def _empty():
        return {"changes": 0, "backups": 0,
                "last_change_ts": None, "last_backup_ts": None}

    days = {}
    for day, etype, cnt, latest in rows:
        key = day.isoformat()
        if key not in days:
            days[key] = _empty()
        ts = latest.isoformat() if latest else None
        if etype in ("DATABASE_BACKUP", "DATABASE_RESTORE",
                     "CREATE_BACKUP", "RESTORE_BACKUP"):
            days[key]["backups"] += cnt
            if ts and (not days[key]["last_backup_ts"] or ts > days[key]["last_backup_ts"]):
                days[key]["last_backup_ts"] = ts
        elif etype in change_types:
            days[key]["changes"] += cnt
            if ts and (not days[key]["last_change_ts"] or ts > days[key]["last_change_ts"]):
                days[key]["last_change_ts"] = ts

    # Snapshot files are the source of truth for the heatmap. A database audit
    # event can outlive a deleted or pruned file, which made the calendar claim
    # snapshots that no longer appeared in the list.
    for day_data in days.values():
        day_data["backups"] = 0
        day_data["last_backup_ts"] = None

    backup_dir = backup_directory()
    if os.path.isdir(backup_dir):
        for f in os.listdir(backup_dir):
            if f.endswith(".sql"):
                mtime = os.path.getmtime(os.path.join(backup_dir, f))
                key = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
                ts = datetime.fromtimestamp(mtime).isoformat()
                if key not in days:
                    days[key] = _empty()
                days[key]["backups"] += 1
                if not days[key]["last_backup_ts"] or ts > days[key]["last_backup_ts"]:
                    days[key]["last_backup_ts"] = ts

    return {"days": days}


@router.get("/system/backups")
def list_backups(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """List available database backups."""
    import os

    backup_dir = backup_directory()
    if not os.path.exists(backup_dir):
        return {"backups": []}

    backups = []
    for f in sorted(os.listdir(backup_dir), reverse=True):
        if f.endswith(".sql"):
            path = os.path.join(backup_dir, f)
            backups.append({
                "filename": f,
                "size_bytes": os.path.getsize(path),
                "created": datetime.fromtimestamp(os.path.getmtime(path), tz=timezone.utc).isoformat(),
            })

    return {"backups": backups}


@router.get("/system/backups/{filename}")
def download_backup(
    filename: str,
    request: Request,
    reason: str = Depends(require_export_reason),
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(reauth_service.require_recent_reauth("backup download")),
):
    """Download a specific backup file."""
    import os
    from fastapi.responses import FileResponse

    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    path = os.path.realpath(os.path.join(backup_directory(), filename))
    if not path.startswith(os.path.realpath(backup_directory()) + os.sep):
        raise HTTPException(status_code=400, detail="Invalid filename")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Backup not found")

    log_admin_action(
        action=AuditActions.BACKUP_DOWNLOADED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="database",
        details={"filename": filename, "reason": reason},
        ip_address=request.client.host if request.client else None,
    )

    return FileResponse(
        path,
        media_type="application/sql",
        filename=filename,
        headers={
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.delete("/system/backups/{filename}")
@limiter.limit("10/minute")
def delete_backup(
    filename: str,
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(reauth_service.require_recent_reauth("backup deletion")),
):
    """Delete a specific backup file."""
    import os

    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    path = os.path.realpath(os.path.join(backup_directory(), filename))
    if not path.startswith(os.path.realpath(backup_directory()) + os.sep):
        raise HTTPException(status_code=400, detail="Invalid filename")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Backup not found")

    os.remove(path)

    log_admin_action(
        action="DELETE_BACKUP",
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="database",
        details={"filename": filename},
        ip_address=request.client.host if request.client else None
    )

    return {"message": "Backup deleted"}


def _restore_database_from_path(
    path: str,
    filename: str,
    admin: User,
    request: Request,
) -> dict:
    """Run psql against one snapshot and audit the outcome."""
    import subprocess
    from urllib.parse import urlparse

    # Validate before the safety snapshot: a rejected upload should not cause
    # any database work at all.
    try:
        validate_sql_dump(path)
    except UnsafeBackupError as exc:
        logger.warning("Rejected unsafe database restore %s: %s", filename, exc)
        raise HTTPException(
            status_code=400,
            detail=(
                "This backup contains SQL that is not allowed in a restore. "
                "It was not applied."
            ),
        )

    # A restore replaces every account and record. Keep a safety snapshot of
    # the current database first; if that fails, do not overwrite it.
    try:
        snapshot = create_database_backup()
        logger.info("Pre-restore safety snapshot created: %s", snapshot)
    except Exception:
        logger.exception("Could not create a pre-restore safety snapshot")
        raise HTTPException(
            status_code=500,
            detail="Could not create a safety snapshot before the restore.",
        )

    # Restores run as the schema owner, never the request-time role and never a
    # superuser. The fallback keeps single-role development installs working;
    # production sets MIGRATOR_DATABASE_URL.
    db_url = (settings.MIGRATOR_DATABASE_URL or "").strip() or settings.DATABASE_URL
    parsed = urlparse(db_url)

    env = os.environ.copy()
    env["PGPASSWORD"] = parsed.password or ""

    try:
        result = subprocess.run(
            [
                "psql",
                "-X",
                "--no-psqlrc",
                "-h", parsed.hostname or "db",
                "-p", str(parsed.port or 5432),
                "-U", parsed.username or "labuser",
                "-d", parsed.path.lstrip("/") or "labdb",
                "-f", path,
                "-v", "ON_ERROR_STOP=1",
                "--single-transaction",
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=300,
        )

        if result.returncode != 0:
            error_msg = result.stderr or "psql restore failed"
            raise Exception(error_msg)

        log_admin_action(
            action="DATABASE_RESTORE",
            admin_user_id=admin.id,
            admin_username=admin.username,
            target_type="database",
            details={"filename": filename, "status": "success"},
            ip_address=request.client.host if request.client else None
        )

        return {"message": f"Database restored from {filename}"}
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=500, detail="Restore timed out after 5 minutes")
    except HTTPException:
        raise
    except Exception:
        logger.exception("Database restore failed")
        raise HTTPException(status_code=500, detail="The restore failed")


@router.post("/system/restore")
@limiter.limit("1/minute")
def restore_backup(
    body: RestoreRequest,
    request: Request,
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("database restore")
    ),
):
    """Restore the database from a snapshot already on this install."""
    filename = body.filename

    if ".." in filename or "/" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    path = os.path.realpath(os.path.join(backup_directory(), filename))
    if not path.startswith(os.path.realpath(backup_directory()) + os.sep):
        raise HTTPException(status_code=400, detail="Invalid filename")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Backup not found")

    return _restore_database_from_path(path, filename, admin, request)


@router.post("/system/restore/upload")
@limiter.limit("1/minute")
def restore_uploaded_backup(
    request: Request,
    file: UploadFile = File(...),
    restore_now: bool = Form(True),
    admin: User = Depends(get_current_admin_user),
    _reauth: object = Depends(
        reauth_service.require_recent_reauth("database restore")
    ),
):
    """Accept a plain SQL snapshot from another installation.

    The file is saved into the normal snapshot directory. With ``restore_now``
    it is applied immediately in one transaction; otherwise it is left in the
    list so an administrator can restore it later. A full restore replaces every
    account, so the caller should warn before using this across versions.
    """
    original = os.path.basename(file.filename or "").strip()
    if not original.lower().endswith(".sql"):
        raise HTTPException(
            status_code=400,
            detail="Upload a plain SQL snapshot (.sql) created by the backup feature.",
        )

    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", original).strip("._") or "backup.sql"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"ocr_uploaded_{stamp}_{safe_name}"
    directory = backup_directory()
    os.makedirs(directory, exist_ok=True)
    path = os.path.realpath(os.path.join(directory, filename))
    if not path.startswith(os.path.realpath(directory) + os.sep):
        raise HTTPException(status_code=400, detail="Invalid filename")

    total = 0
    try:
        with open(path, "wb") as output:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_BACKUP_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="Snapshot is larger than the 512 MB upload limit.",
                    )
                output.write(chunk)
    except HTTPException:
        try:
            os.remove(path)
        except OSError:
            pass
        raise
    except Exception as exc:
        try:
            os.remove(path)
        except OSError:
            pass
        raise HTTPException(status_code=500, detail=f"Could not save upload: {exc}")
    finally:
        file.file.close()

    if total == 0:
        try:
            os.remove(path)
        except OSError:
            pass
        raise HTTPException(status_code=400, detail="The uploaded snapshot is empty.")

    log_admin_action(
        action="BACKUP_UPLOADED",
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="database",
        details={"filename": filename, "size_bytes": total, "restore_now": restore_now},
        ip_address=request.client.host if request.client else None,
    )

    if not restore_now:
        return {
            "message": f"Snapshot uploaded as {filename}",
            "filename": filename,
            "size_bytes": total,
            "restored": False,
        }

    result = _restore_database_from_path(path, filename, admin, request)
    return {
        "filename": filename,
        "size_bytes": total,
        "restored": True,
        **result,
    }


@router.get("/system/security-metrics")
def security_metrics_snapshot(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Four control-effectiveness signals, for the health view.

    Failed MFA per 1,000 sign-ins comes from the append-only security event
    store. Revocation latency, wiki auth subrequests, and pool saturation are
    process counters; each says so in `measured` so nobody reads a since-start
    number as a 24-hour one.
    """
    from app.services import security_metrics

    since = datetime.now(timezone.utc) - timedelta(hours=24)
    rows = (
        db.query(SecurityEvent.event_type, func.count(SecurityEvent.id))
        .filter(
            SecurityEvent.occurred_at >= since,
            SecurityEvent.event_type.in_(("auth.login", "auth.mfa_failed")),
        )
        .group_by(SecurityEvent.event_type)
        .all()
    )
    counts = {event_type: count for event_type, count in rows}
    sign_ins = int(counts.get("auth.login", 0))
    mfa_failed = int(counts.get("auth.mfa_failed", 0))

    data = security_metrics.snapshot()
    data["generated_at"] = datetime.now(timezone.utc).isoformat()
    data["mfa"] = {
        "window_hours": 24,
        "sign_ins": sign_ins,
        "failed": mfa_failed,
        "failed_per_1000": round(mfa_failed * 1000 / sign_ins, 1) if sign_ins else 0.0,
    }
    return data


@router.get("/system/status")
def system_status(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """Minimal, plain-language status for non-technical admins. Every item is
    derived from THIS install (the database, the entitlement, this instance's own
    disk) rather than the whole Docker daemon or hardcoded assumptions, so it
    never reports on content that is not loaded and does not drift between
    OCR-Lite and OCR-Enterprise. The deep firewall/network/security diagnostics
    live in the Advanced section, not here."""
    import shutil
    from sqlalchemy import text
    from app import entitlement

    items = []

    def add(name, status, detail, commands=None):
        item = {"name": name, "status": status, "detail": detail}
        if commands:
            item["commands"] = list(commands)
        items.append(item)

    # 0. Deployment identity. On a failover instance this is the first thing an
    #    operator must see: the data and release may not match the primary.
    try:
        from app.services import instance_identity

        identity = instance_identity.snapshot()
        identity_status = "warning" if identity["mode"] in {"failover", "unknown"} else "ok"
        add("Instance", identity_status, identity["detail"])
    except Exception:
        add("Instance", "warning", "Could not read this host's deployment identity.")

    # 1. Platform + 2. Database (single DB round-trip)
    try:
        db.execute(text("SELECT 1"))
        add("Platform", "ok", "The platform is running and the database is reachable.")
    except Exception:
        add("Platform", "error", "The database is not reachable. Students cannot sign in until this is fixed.")

    # 3. Disk space (this host)
    try:
        u = shutil.disk_usage("/labs")
        free_gb = round(u.free / (1024**3), 1)
        used_pct = round(u.used / u.total * 100)
        if used_pct >= 95:
            add("Disk space", "error", f"Only {free_gb} GB free ({used_pct}% used). Free up space now; labs may fail to start.")
        elif used_pct >= 85:
            add("Disk space", "warning", f"{free_gb} GB free ({used_pct}% used). Getting full; plan to free up space soon.")
        else:
            add("Disk space", "ok", f"{free_gb} GB free ({used_pct}% used).")
    except Exception:
        add("Disk space", "warning", "Could not read disk usage.")

    # 4. Active sessions (from this install's DB -- naturally scoped to this instance)
    try:
        from app.models import LabSession
        active = db.query(func.count(LabSession.id)).filter(LabSession.status == "running").scalar() or 0
        if active:
            add("Active sessions", "ok", f"{active} student lab session{'s' if active != 1 else ''} running right now.")
        else:
            add("Active sessions", "ok", "No lab sessions running right now.")
    except Exception:
        add("Active sessions", "warning", "Could not read active sessions.")

    # 5. Prebuilt lab images. When on-demand builds are disabled, a student who
    #    opens an unbuilt lab is refused; this surfaces the exact command an
    #    operator must run for each lab a student recently tried to launch.
    try:
        from app.services import lab_preflight

        item = lab_preflight.prebuild_health(db, docker_manager.client)
        if item:
            add(
                item["name"],
                item["status"],
                item["detail"],
                commands=item.get("commands"),
            )
    except Exception:
        add("Lab images", "warning", "Could not check prebuilt lab images.")

    # 6. Backups -- same dir the backup writer and the Backups tab use.
    try:
        import os
        bdir = backup_directory()
        newest = None
        if os.path.isdir(bdir):
            files = [os.path.join(bdir, f) for f in os.listdir(bdir) if f.endswith((".sql", ".gz", ".tar", ".zip"))]
            if files:
                newest = max(os.path.getmtime(f) for f in files)
        if newest is None:
            add("Backups", "warning", "No backup found yet. Create one from the Backups tab.")
        else:
            import time
            age_days = (time.time() - newest) / 86400
            if age_days <= 7:
                add("Backups", "ok", f"Last backup was {int(age_days)} day{'s' if int(age_days) != 1 else ''} ago.")
            else:
                add("Backups", "warning", f"Last backup was {int(age_days)} days ago. Consider making a fresh one.")
    except Exception:
        add("Backups", "warning", "Could not check backups.")

    # 7. Data-integrity ledger (live summary; full chain and quality checks run
    #    from the host schedule).
    try:
        from app.services.db_integrity import ledger_summary

        summary = ledger_summary(engine)
        status, label, detail = _integrity_status(summary)
        add("Data integrity", status, f"{label}. {detail}")
    except Exception:
        add("Data integrity", "warning", "Could not read the integrity ledger.")

    # 8. HA status (only when the host collector installed a snapshot). The
    #    panel is read-only and a single-node install gets no extra rows.
    try:
        from app.services import ha_status

        items.extend(ha_status.attention_items())
    except Exception:
        pass

    # 9. Core secrets (rolled up; VPN/operator items live in Advanced)
    try:
        jwt = settings.JWT_SECRET or ""
        db_url = settings.DATABASE_URL or ""
        weak = []
        if len(jwt) < 32 or jwt in ("your-super-secret-jwt-key", "changeme"):
            weak.append("sign-in secret")
        if "labpass" in db_url or not db_url:
            weak.append("database password")
        if weak:
            add("Core secrets", "warning", f"Using a default {', '.join(weak)}. Fine for an isolated classroom, but rotate before internet use (see Advanced).")
        else:
            add("Core secrets", "ok", "Sign-in secret and database password are set.")
    except Exception:
        add("Core secrets", "warning", "Could not check secrets.")

    statuses = [i["status"] for i in items]
    overall = "error" if "error" in statuses else ("warning" if "warning" in statuses else "ok")
    return {"items": items, "overall": overall, "edition": entitlement.edition_name()}


@router.get("/system/identity", summary="Which instance is serving this request")
def system_identity(
    _admin: User = Depends(get_current_admin_user),
):
    """Return the local deployment identity.

    This is deliberately local: it never probes a peer, never promotes a
    database, and works when the optional HA collector is not installed. The
    admin UI uses it to show the instance, its role, and an immediate failover
    banner.
    """
    from app.services import instance_identity

    return instance_identity.snapshot()


@router.get("/system/ha", summary="Read-only HA status snapshot")
def system_ha_status(
    _admin: User = Depends(get_current_admin_user),
):
    """Return the sanitised high-availability snapshot for the admin card.

    The host collector writes the file; this endpoint only reads it. There is
    no query parameter, no write path, and no peer probe.
    """
    from app.services import ha_status

    return ha_status.snapshot()


@router.get("/system/release", summary="Compare this installation with the latest GitHub release")
async def system_release_status(
    force: bool = Query(False),
    admin: User = Depends(get_current_admin_user),
):
    """Return the installed version, latest GitHub release, and upgrade path.

    The result is cached for 15 minutes. A GitHub outage returns the last good
    result as stale, or ``unknown`` on a first check; the admin page keeps
    working either way. This endpoint never deploys or changes anything.
    """
    from app.services import release_check

    return await asyncio.to_thread(release_check.get_status, force)


@router.get("/system/software-integrity", summary="Verify deployed lab content against the release manifest")
def software_integrity_status(
    admin: User = Depends(get_current_admin_user),
):
    """Recompute the lab content hashes and compare them with the release manifest.

    The manifest is generated from supply-chain.lock.json at build time. This is
    the runtime half of the supply-chain check: it proves the mounted lab tree
    still matches the reviewed release and reports the running image digest and
    build revision for the audit trail.
    """
    from app.services import software_integrity

    return software_integrity.verify_cached()


def _integrity_status(summary: dict) -> tuple[str, str, str]:
    """Map a ledger summary to the portal's status, label, and detail."""
    if not summary.get("available"):
        return (
            "warning",
            "Integrity check unavailable",
            "The append-only ledger requires PostgreSQL.",
        )
    if not summary.get("installed"):
        return (
            "error",
            "Ledger not installed",
            "Restart the backend so the ledger migration can run, then check again.",
        )

    entries = int(summary.get("entries") or 0)
    unattributed = int(summary.get("unattributed_7d") or 0)
    unreviewed = int(summary.get("unreviewed_7d") or 0)
    if unreviewed:
        return (
            "warning",
            "Review needed",
            f"{unreviewed} unreviewed write"
            f"{'s' if unreviewed != 1 else ''} in the last 7 days. "
            "Open Admin, then System, then Integrity to review the table, "
            "operation, and decision.",
        )
    if unattributed:
        return (
            "ok",
            "Reviewed",
            f"{unattributed} unattributed write"
            f"{'s' if unattributed != 1 else ''} in the last 7 days "
            "have a recorded administrator review. The original ledger "
            "entries remain unchanged.",
        )
    if entries == 0:
        return (
            "ok",
            "Ledger active",
            "The ledger is installed and has no recorded writes yet.",
        )
    return (
        "ok",
        "Ledger active",
        f"{entries} append-only entr{'ies' if entries != 1 else 'y'}; "
        "no unattributed writes in the last 7 days.",
    )


@router.get("/system/data-integrity")
def get_data_integrity_status(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Live, read-only summary of the append-only integrity ledger.

    Full chain verification, data-quality checks, and signed checksum manifests
    run from the host schedule so they do not compete with request traffic.
    """
    from datetime import datetime, timezone

    from app.services.db_integrity import ledger_summary

    summary = ledger_summary(engine)
    status, label, message = _integrity_status(summary)
    return {
        **summary,
        "status": status,
        "label": label,
        "message": message,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


class IntegrityReviewRequest(BaseModel):
    table: str = Field(..., min_length=1, max_length=64)
    operation: str = Field(..., min_length=1, max_length=8)
    decision: Literal["expected", "investigated", "escalated"]
    note: str = Field(..., min_length=10, max_length=2000)


@router.post("/system/data-integrity/review")
@limiter.limit("10/minute")
def review_data_integrity_write(
    request: Request,
    payload: IntegrityReviewRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Record an administrator review of an unattributed ledger write.

    The ledger itself is append-only. This endpoint only adds a signed-in
    reviewer's decision and reason; it never edits or removes evidence.
    """
    from app.services.db_integrity import (
        LEDGER_TABLES,
        REVIEW_DECISIONS,
        ledger_summary,
        record_review,
    )

    operation = payload.operation.strip().upper()
    if payload.table not in LEDGER_TABLES:
        raise HTTPException(status_code=400, detail="Unknown ledger table")
    if operation not in {"INSERT", "UPDATE", "DELETE"}:
        raise HTTPException(status_code=400, detail="Unknown ledger operation")
    if payload.decision not in REVIEW_DECISIONS:
        raise HTTPException(status_code=400, detail="Unknown review decision")
    note = payload.note.strip()
    if len(note) < 10:
        raise HTTPException(
            status_code=400,
            detail="Add a review note of at least 10 characters so the decision can be audited.",
        )

    summary = ledger_summary(engine)
    match = next(
        (
            row
            for row in summary.get("unattributed", [])
            if row.get("table") == payload.table
            and row.get("operation") == operation
            and int(row.get("unreviewed_count") or 0) > 0
        ),
        None,
    )
    if match is None:
        raise HTTPException(
            status_code=409,
            detail=(
                "No unreviewed write matches that table and operation. "
                "Refresh the integrity status and try again."
            ),
        )

    review = record_review(
        db,
        table_name=payload.table,
        operation=operation,
        write_count=int(match.get("unreviewed_count") or 0),
        decision=payload.decision,
        note=note,
        reviewed_by_id=admin.id,
        reviewed_by_username=admin.username,
    )
    log_admin_action(
        action=AuditActions.DATA_INTEGRITY_REVIEWED,
        admin_user_id=admin.id,
        admin_username=admin.username,
        target_type="data_integrity_review",
        target_id=review["id"],
        target_identifier=f"{payload.table}:{operation}",
        details={
            "table": payload.table,
            "operation": operation,
            "decision": payload.decision,
            "write_count": review["write_count"],
            "note": note,
        },
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Review recorded", "review": review}


def _start_stress_test_run(
    *,
    level: int,
    num_users: int,
    concurrent_spawns: int = 5,
    lab_slug: str | None = None,
    admin_id: int | None = None,
) -> dict:
    """Validate and launch a stress-test thread, returning its run metadata."""
    # Check if a test is already running
    active_id, _ = _stress_find_active()
    if active_id:
        raise HTTPException(status_code=409, detail="A stress test is already running")

    if level not in (1, 2, 3, 4):
        raise HTTPException(status_code=400, detail="Level must be 1, 2, 3, or 4")

    if num_users < 1 or num_users > 200:
        raise HTTPException(status_code=400, detail="Users must be between 1 and 200")

    run_id = str(_uuid.uuid4())[:8]

    # Custom cancel flag that also checks for a sentinel file on disk.
    # This handles the multi-worker case: the cancel request may land on
    # a different uvicorn worker than the one running the test thread.
    class _CancelFlag:
        def __init__(self, rid):
            self._event = threading.Event()
            self._path = os.path.join(_STRESS_DIR, f"{rid}_cancel")
        def set(self):
            self._event.set()
        def is_set(self):
            if self._event.is_set():
                return True
            if os.path.exists(self._path):
                self._event.set()  # latch so file check is one-time
                return True
            return False

    cancel_flag = _CancelFlag(run_id)
    _stress_cancel_flags[run_id] = cancel_flag

    # Clean up old events/state files
    os.makedirs(_STRESS_DIR, exist_ok=True)
    for fname in os.listdir(_STRESS_DIR):
        try:
            os.remove(os.path.join(_STRESS_DIR, fname))
        except Exception:
            pass

    _stress_write_state(run_id, {
        "status": "running",
        "level": level,
        "users": num_users,
        "concurrent_spawns": concurrent_spawns,
        "lab_slug": lab_slug,
        "results": None,
        "started_at": datetime.now(timezone.utc).strftime("%H:%M:%S"),
        "admin_id": admin_id,
    })

    def event_callback(event):
        _stress_append_event(run_id, event)
        if event.get("type") == "complete":
            state = _stress_read_state(run_id)
            state["results"] = event.get("results")
            # Leave the run "running" until the thread has removed its temporary
            # users, so a second run cannot start while cleanup is in progress.
            _stress_write_state(run_id, state)
            if level == 4:
                _record_capacity_test_result(event.get("results") or {})

    def _run_in_thread():
        final_status = "error"
        result = None
        try:
            from stress_test import run_stress_test
            result = run_stress_test(
                level=level,
                users=num_users,
                concurrent_spawns=concurrent_spawns,
                lab_slug=lab_slug,
                event_callback=event_callback,
                cancel_flag=cancel_flag,
            )
            final_status = "cancelled" if result.get("cancelled") else "completed"
        except Exception as exc:
            logger.error("Stress test error for run %s: %s", run_id, exc)
            _stress_append_event(run_id, {
                "type": "line",
                "timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S"),
                "level": "error",
                "message": f"Stress test crashed: {str(exc)[:200]}",
            })
        finally:
            # App-started runs create temporary accounts. Remove them even when
            # the test was cancelled or crashed, before publishing the final
            # status so the admin UI cannot start another run mid-cleanup.
            _stress_cleanup_users(run_id)
            state = _stress_read_state(run_id)
            state["status"] = final_status
            if result is not None:
                state["results"] = result
            _stress_write_state(run_id, state)
            _stress_cancel_flags.pop(run_id, None)

    t = threading.Thread(target=_run_in_thread, daemon=True)
    t.start()

    return {"run_id": run_id, "level": level, "users": num_users, "status": "running"}


@router.post("/stress-test")
def start_stress_test(
    body: StressTestRequest,
    admin: User = Depends(get_current_admin_user),
):
    """
    Launch a stress test in the background.

    Body:
        level: 1|2|3|4
        users: int (default 45)
        concurrent_spawns: int (default 5, level 3/4 only)
        lab_slug: str|null
    """
    return _start_stress_test_run(
        level=body.level,
        num_users=body.users,
        concurrent_spawns=body.concurrent_spawns,
        lab_slug=body.lab_slug or None,
        admin_id=admin.id,
    )


@router.get("/stress-test/active")
def get_active_stress_test(
    admin: User = Depends(get_current_admin_user),
):
    """Return the currently active stress test (if any)."""
    rid, state = _stress_find_active()
    if rid and state:
        return {
            "run_id": rid,
            "status": state["status"],
            "level": state.get("level", 1),
            "users": state.get("users", 0),
            "started_at": state.get("started_at", ""),
            "event_count": _stress_count_events(rid),
        }
    return {"run_id": None, "status": "idle"}


@router.get("/stress-test/events/{run_id}")
def get_stress_test_events(
    run_id: str,
    after: int = 0,
    admin: User = Depends(get_current_admin_user),
):
    """Return events for a stress test run starting after index `after`."""
    state = _stress_read_state(run_id)
    if not state:
        return {"run_id": run_id, "error": "not_found", "events": []}
    events = _stress_read_events(run_id, after)
    event_count = after + len(events)
    return {
        "run_id": run_id,
        "status": state.get("status", "unknown"),
        "level": state.get("level", 1),
        "users": state.get("users", 0),
        "event_count": event_count,
        "events": events,
        "results": state.get("results") if state.get("status") != "running" else None,
    }


@router.post("/stress-test/cancel")
def cancel_stress_test(
    body: StressCancelRequest,
    admin: User = Depends(get_current_admin_user),
):
    """Cancel a running stress test."""
    run_id = body.run_id
    # Try local cancel flag first (works if this is the worker that started it)
    flag = _stress_cancel_flags.get(run_id)
    if flag:
        flag.set()
        return {"cancelled": True, "run_id": run_id}
    # If not found locally, write a cancel sentinel file for the other worker
    state_path = _stress_existing_file(run_id, "state.json")
    if state_path is None:
        return {"cancelled": False, "message": "Run not found or already completed"}
    cancel_path = os.path.join(
        os.path.dirname(state_path),
        os.path.basename(state_path)[: -len("state.json")] + "cancel",
    )
    try:
        os.makedirs(_STRESS_DIR, exist_ok=True)
        with open(cancel_path, "w") as f:
            f.write("cancel")
        return {"cancelled": True, "run_id": run_id}
    except Exception:
        return {"cancelled": False, "message": "Run not found or already completed"}


@router.post("/stress-test/report")
def generate_stress_report_pdf(
    body: dict,
    request: Request,
    reason: str = Depends(require_export_reason),
    admin: User = Depends(get_current_admin_user),
):
    """Generate a PDF report from stress test results."""
    from fastapi.responses import Response
    try:
        try:
            from app.services.stress_report import generate_stress_report
        except ImportError:
            raise HTTPException(status_code=404, detail="Stress reporting is not available in this edition")
        pdf_bytes = generate_stress_report(body)
        log_admin_action(
            action=AuditActions.REPORT_EXPORTED,
            admin_user_id=admin.id,
            admin_username=admin.username,
            target_type="stress_test_report",
            details={"format": "pdf", "reason": reason},
            ip_address=request.client.host if request.client else None,
        )
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="stress_test_report.pdf"'
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to generate stress test report: %s", e)
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


@router.get("/stress-test/last-result")
def get_last_stress_result(
    admin: User = Depends(get_current_admin_user),
):
    """Return the most recent completed/cancelled stress test results."""
    state = _last_completed_stress_state()
    if state:
        return {
            "run_id": state.get("run_id"),
            "status": state.get("status"),
            "level": state.get("level", 1),
            "users": state.get("users", 0),
            "started_at": state.get("started_at", ""),
            "results": state.get("results"),
        }
    return {"run_id": None, "status": "none", "results": None}


@router.get("/rangebox-capacity")
def get_rangebox_capacity(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Return the RangeBox capacity policy and the last capacity test.

    The live cap is ``rangebox_capacity_percent`` of the host's computed
    maximum. ``MAX_CONCURRENT_RANGEBOXES`` in the environment still pins an
    exact cap and takes precedence over the percentage.
    """
    from app.services import rangebox_capacity

    computed = docker_manager._computed_rangebox_max()
    percent, stress_max = rangebox_capacity.get_capacity_policy(db)
    override = docker_manager._RANGEBOX_MAX_OVERRIDE or None
    effective = docker_manager.MAX_CONCURRENT_RANGEBOXES
    running = docker_manager._count_running_rangeboxes()
    last_state = _last_completed_stress_state()
    tested_at = None
    try:
        from app.services.settings_service import get_setting

        tested_at = get_setting(db, "rangebox_stress_tested_at", "") or None
    except Exception:
        pass
    last_test = None
    if last_state:
        results = last_state.get("results") or {}
        last_test = {
            "run_id": last_state.get("run_id"),
            "level": last_state.get("level", 1),
            "users": last_state.get("users", 0),
            "started_at": last_state.get("started_at", ""),
            "spawned": results.get("prespawn_succeeded"),
            "total": results.get("prespawn_total"),
            "passed": results.get("all_thresholds_passed"),
        }
    return {
        "computed_max": computed,
        "stress_max": stress_max,
        "measured_at": tested_at,
        "percent": percent,
        "effective_max": effective,
        "override": override,
        "running": running,
        "available": (
            running < effective
            and docker_manager.has_rangebox_memory_headroom()
            and docker_manager.has_rangebox_disk_headroom()
        ),
        "last_test": last_test,
    }


@router.post("/rangebox-capacity/test")
def run_rangebox_capacity_test(
    body: dict | None = None,
    admin: User = Depends(get_current_admin_user),
):
    """Run a Level 4 RangeBox ceiling test.

    The test spawns the host's computed maximum by default so the result can be
    recorded as the measured ceiling and the live cap is recalculated from it.
    An administrator can pass a smaller ``users`` value for a quicker check,
    but that run is not used to lower the production ceiling.
    """
    body = body or {}
    computed = docker_manager._computed_rangebox_max()
    requested = body.get("users")
    try:
        users = int(requested) if requested is not None else computed
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Users must be a whole number")
    users = max(1, min(users, max(computed, 1)))

    return _start_stress_test_run(
        level=4,
        num_users=users,
        concurrent_spawns=body.get("concurrent_spawns", 5),
        admin_id=admin.id,
    )


@router.post("/stress-test/cleanup")
def stress_test_cleanup(
    admin: User = Depends(get_current_admin_user),
):
    """Clean up stress test users and data from the database."""
    try:
        from stress_test import cleanup_test_data
        messages = []

        def emit(msg, level="info"):
            messages.append(msg)

        cleanup_test_data(emit=emit)
        return {"success": True, "messages": messages}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {str(e)}")







# --- Stress-test run state -----------------------------------------------
# The endpoints above share a small file-backed run store so the status
# endpoints can be served by any uvicorn worker, not just the one that
# started the test.
_STRESS_DIR = os.environ.get(
    "OCR_STRESS_DIR",
    os.path.join(run_state_dir(), "stress"),
)
_stress_cancel_flags: dict[str, threading.Event] = {}
_stress_state_lock = threading.Lock()


def _stress_path(run_id: str, suffix: str) -> str:
    return os.path.join(_STRESS_DIR, f"{run_id}_{suffix}")


def _stress_existing_file(run_id: str, suffix: str) -> str | None:
    """Return an existing run file without building a path from *run_id*.

    Read endpoints accept a run identifier from the client. The path is taken
    from the directory listing instead of being joined with that value, so a
    crafted identifier cannot escape ``_STRESS_DIR``.
    """
    try:
        names = os.listdir(_STRESS_DIR)
    except OSError:
        return None
    wanted = f"{run_id}_{suffix}"
    for name in names:
        if name == wanted:
            return os.path.join(_STRESS_DIR, name)
    return None


def _stress_read_state(run_id: str) -> dict:
    path = _stress_existing_file(run_id, "state.json")
    if path is None:
        return {}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (FileNotFoundError, ValueError, OSError):
        return {}


def _stress_write_state(run_id: str, state: dict) -> None:
    os.makedirs(_STRESS_DIR, exist_ok=True)
    path = _stress_path(run_id, "state.json")
    temp_path = f"{path}.tmp"
    with _stress_state_lock:
        with open(temp_path, "w", encoding="utf-8") as handle:
            json.dump(state, handle)
        os.replace(temp_path, path)


def _stress_append_event(run_id: str, event: dict) -> None:
    os.makedirs(_STRESS_DIR, exist_ok=True)
    with _stress_state_lock:
        with open(_stress_path(run_id, "events.jsonl"), "a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, default=str) + "\n")


def _stress_cleanup_users(run_id: str) -> None:
    """Remove the temporary users created by an app-started stress test.

    The CLI keeps its opt-in ``--cleanup`` behaviour. Runs launched from the
    admin UI are short-lived smoke or capacity tests, so their accounts must not
    be left in the user list. Cleanup failures are reported in the run log and
    do not hide the test results.
    """
    def emit(message: str, level: str = "info") -> None:
        _stress_append_event(run_id, {
            "type": "line",
            "timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S"),
            "level": level,
            "message": message,
        })

    emit("Removing stress-test users...")
    try:
        from stress_test import cleanup_test_data
        cleanup_test_data(emit=emit)
    except Exception as exc:
        logger.warning("Stress-test user cleanup failed for run %s: %s", run_id, exc)
        emit(f"Cleanup failed: {str(exc)[:200]}", level="error")


def _stress_read_events(run_id: str, after: int = 0) -> list[dict]:
    path = _stress_existing_file(run_id, "events.jsonl")
    if path is None:
        return []
    events = []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            for index, line in enumerate(handle):
                if index < after:
                    continue
                line = line.strip()
                if not line:
                    continue
                try:
                    events.append(json.loads(line))
                except ValueError:
                    continue
    except FileNotFoundError:
        return []
    return events


def _stress_count_events(run_id: str) -> int:
    path = _stress_existing_file(run_id, "events.jsonl")
    if path is None:
        return 0
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return sum(1 for line in handle if line.strip())
    except FileNotFoundError:
        return 0


def _stress_find_active() -> tuple[str | None, dict]:
    try:
        names = os.listdir(_STRESS_DIR)
    except FileNotFoundError:
        return None, {}
    for name in sorted(names, reverse=True):
        if not name.endswith("_state.json"):
            continue
        run_id = name[: -len("_state.json")]
        state = _stress_read_state(run_id)
        if state.get("status") == "running":
            return run_id, state
    return None, {}


def _last_completed_stress_state() -> dict | None:
    """Return the most recent completed or cancelled run with results."""
    try:
        names = sorted(os.listdir(_STRESS_DIR), reverse=True)
    except FileNotFoundError:
        return None
    for name in names:
        if not name.endswith("_state.json"):
            continue
        run_id = name[: -len("_state.json")]
        state = _stress_read_state(run_id)
        if state.get("status") in ("completed", "cancelled") and state.get("results"):
            return {"run_id": run_id, **state}
    return None


def _record_capacity_test_result(results: dict) -> None:
    """Persist a Level 4 run as the measured ceiling when it filled the host.

    A small ad-hoc VNC test should not lower the production ceiling. Only a run
    that attempted at least 90% of the computed maximum is treated as a
    capacity calibration.
    """
    if results.get("cancelled"):
        return
    try:
        total = int(results.get("prespawn_total") or 0)
        succeeded = int(results.get("prespawn_succeeded") or 0)
    except (TypeError, ValueError):
        return
    if total <= 0 or succeeded <= 0:
        return

    computed = docker_manager._computed_rangebox_max()
    if total < max(1, int(computed * 0.9)):
        return

    try:
        from app.services import rangebox_capacity

        rangebox_capacity.record_stress_ceiling(succeeded, computed)
    except Exception as exc:
        logger.warning("Could not record the RangeBox stress ceiling: %s", exc)


class RetentionPolicyRequest(BaseModel):
    retention_until: datetime | None = None
    note: str = Field("", max_length=500)


class RetentionCompleteRequest(BaseModel):
    note: str = Field("", max_length=500)
    reference: str = Field("", max_length=200)


def _retention_policy(course) -> dict:
    return {
        "course_id": course.id,
        "course_code": course.code,
        "retention_until": course.retention_until.isoformat() if course.retention_until else None,
        "retention_note": course.retention_note,
        "retention_set_by_id": course.retention_set_by_id,
        "retention_set_at": course.retention_set_at.isoformat() if course.retention_set_at else None,
    }


def _retention_counts(db, course_id: int) -> dict:
    """Return every retention count for a course in one database round trip."""
    from sqlalchemy import func, select

    from app.models import (
        Achievement,
        CourseEnrollment,
        CourseLabAssignment,
        ExerciseQuizAttempt,
        FlagAttempt,
        LabCompletion,
        LabSession,
        QuizAttempt,
    )

    user_ids = select(CourseEnrollment.user_id).where(
        CourseEnrollment.course_id == course_id
    )
    lab_ids = select(CourseLabAssignment.lab_id).where(
        CourseLabAssignment.course_id == course_id
    )

    def count(column, *where):
        return (
            select(func.count())
            .select_from(column)
            .where(*where)
            .scalar_subquery()
        )

    row = db.execute(
        select(
            count(CourseEnrollment, CourseEnrollment.course_id == course_id),
            count(LabSession, LabSession.user_id.in_(user_ids)),
            count(
                LabCompletion,
                LabCompletion.user_id.in_(user_ids),
                LabCompletion.lab_id.in_(lab_ids),
            ),
            count(FlagAttempt, FlagAttempt.user_id.in_(user_ids)),
            count(QuizAttempt, QuizAttempt.user_id.in_(user_ids)),
            count(ExerciseQuizAttempt, ExerciseQuizAttempt.user_id.in_(user_ids)),
            count(
                Achievement,
                Achievement.user_id.in_(user_ids),
                Achievement.course_id == course_id,
            ),
        )
    ).one()
    keys = (
        "enrollments",
        "lab_sessions",
        "lab_completions",
        "flag_attempts",
        "quiz_attempts",
        "exercise_quiz_attempts",
        "achievements",
    )
    return {
        key: int(value or 0)
        for key, value in zip(keys, row, strict=False)
    }


@router.get("/retention/due")
def list_retention_due(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    from app.models import Course

    # The column is stored as naive UTC. Filter in SQL instead of loading every
    # course with a retention date and comparing dates in Python.
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None)
    rows = (
        db.query(Course)
        .filter(
            Course.retention_until.isnot(None),
            Course.retention_until <= cutoff,
        )
        .all()
    )
    return {"due": [_retention_policy(course) for course in rows]}


@router.get("/courses/{course_id}/retention")
def get_retention_policy(
    course_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    from app.models import Course

    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return _retention_policy(course)


@router.put("/courses/{course_id}/retention")
def set_retention_policy(
    course_id: int,
    payload: RetentionPolicyRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    from app.models import Course

    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    course.retention_until = payload.retention_until
    course.retention_note = (payload.note or "").strip()[:500] or None
    course.retention_set_by_id = admin.id
    course.retention_set_at = datetime.now(timezone.utc)
    log_activity(
        db,
        EventTypes.RETENTION_POLICY_SET,
        actor_id=admin.id,
        target_type="course",
        target_id=course.id,
        target_label=course.code,
        detail={"retention_until": course.retention_until.isoformat() if course.retention_until else None},
        commit=False,
    )
    db.commit()
    db.refresh(course)
    return _retention_policy(course)


@router.post("/courses/{course_id}/retention/preview")
def preview_retention(
    course_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    from app.models import Course, RetentionRun

    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    counts = _retention_counts(db, course_id)
    run = RetentionRun(
        course_id=course_id,
        actor_id=admin.id,
        action="preview",
        counts=json.dumps(counts),
    )
    db.add(run)
    log_activity(
        db,
        EventTypes.RETENTION_PREVIEW,
        actor_id=admin.id,
        target_type="course",
        target_id=course.id,
        target_label=course.code,
        detail=counts,
        commit=False,
    )
    db.commit()
    db.refresh(run)
    return {
        "run_id": run.id,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "policy": _retention_policy(course),
        "counts": counts,
    }


@router.post("/courses/{course_id}/retention/complete")
def complete_retention(
    course_id: int,
    payload: RetentionCompleteRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """Record the operator's completed purge after the documented runbook step.

    The platform deliberately does not auto-delete learner records. The operator
    takes a backup, runs the documented purge, then records the reference here.
    """
    from app.models import Course, RetentionRun

    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    counts = _retention_counts(db, course_id)
    run = RetentionRun(
        course_id=course_id,
        actor_id=admin.id,
        action="completed",
        counts=json.dumps(counts),
        note=(payload.note or "").strip()[:500] or None,
        reference=(payload.reference or "").strip()[:200] or None,
    )
    db.add(run)
    log_activity(
        db,
        EventTypes.RETENTION_COMPLETED,
        actor_id=admin.id,
        target_type="course",
        target_id=course.id,
        target_label=course.code,
        detail={"reference": run.reference},
        commit=False,
    )
    db.commit()
    db.refresh(run)
    return {
        "run_id": run.id,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "counts": counts,
        "reference": run.reference,
    }


@router.get("/courses/{course_id}/retention/runs")
def list_retention_runs(
    course_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    from app.models import RetentionRun

    rows = (
        db.query(RetentionRun)
        .filter(RetentionRun.course_id == course_id)
        .order_by(RetentionRun.id.desc())
        .limit(50)
        .all()
    )
    return {
        "runs": [
            {
                "id": row.id,
                "action": row.action,
                "actor_id": row.actor_id,
                "counts": json.loads(row.counts) if row.counts else {},
                "note": row.note,
                "reference": row.reference,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ]
    }
