"""
Lab management routes - spawn, stop, and manage lab sessions
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import PlainTextResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone, timedelta
import asyncio
import hashlib
import logging
import os
import json
import secrets
import yaml
from functools import lru_cache
from pathlib import Path

from app.services import flag_rotation


def _prebuild_progress():
    """Read the background lab-prebuild progress file (written by
    prebuild-labs.sh into the labs dir). None when there is no prebuild in
    flight or it finished long ago."""
    path = os.path.join(os.environ.get("LABS_DIR", "/labs"), ".prebuild-progress.json")
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return None

from app.database import get_db
from app.auth import (
    enforce_not_impersonating,
    get_current_active_user,
    is_impersonating,
)
from app.models import User, Lab, LabSession, WireGuardConfig
from app.services.docker_manager import DockerManager, get_subnet_id, RangeBoxCapacityError, rangebox_spawn_lock
from app.services.wireguard_manager import WireGuardManager
from app.config import settings
from app.ratelimit import create_limiter, user_or_ip_key
from app.crypto import encrypt_private_key, decrypt_private_key, is_encrypted
from app.services.activity import log_activity, EventTypes
from app.services import settings_service
from app.services import accommodations
from app.services import lab_preflight


def _accommodation_percent(db, user: User | None = None) -> int:
    """Effective timed-session percentage for a learner (kept for callers/tests)."""
    return accommodations.effective_percent(db, user.id if user else None)


def _session_duration(db, user: User | None = None) -> timedelta:
    """Normal session length scaled by the learner's accommodation."""
    try:
        hours = int(settings_service.get_setting(db, "default_session_hours", "2"))
    except (TypeError, ValueError):
        hours = 2
    percent = _accommodation_percent(db, user)
    minutes = int(hours * 60 * percent / 100)
    return timedelta(minutes=minutes)


def _session_flag_value(static_flag: str) -> str:
    if static_flag.startswith("OCR{") and static_flag.endswith("}"):
        inner = static_flag[4:-1]
    else:
        inner = "session_flag"
    return f"OCR{{{inner}_{secrets.token_hex(4)}}}"


def _render_flag_for_plan(plan: dict) -> str:
    """Derive the per-session flag from the render plan's static flag.

    The ``labs`` table no longer carries a ``flag`` column; the static value
    lives in ``lab.yaml`` and reaches us through the cached render plan.
    """
    static_flag = str((plan or {}).get("static_flag") or "").strip()
    return _session_flag_value(static_flag or "OCR{session_flag}")


@lru_cache(maxsize=512)
def _flag_render_plan(lab_slug: str) -> dict | None:
    """Read the runtime flag-render contract from the lab's lab.yaml.

    The metadata is authored in lab.yaml; reading it from the read-only /labs
    mount avoids a database migration for a launch-only concern.
    """
    labs_dir = Path(os.environ.get("LABS_DIR", "/labs"))
    if not labs_dir.exists():
        labs_dir = Path(__file__).resolve().parents[3] / "labs"
    for candidate in labs_dir.rglob(f"{lab_slug}/lab.yaml"):
        try:
            data = yaml.safe_load(candidate.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            continue
        path = str(data.get("flag_path") or "").strip()
        service = str(data.get("flag_service") or "").strip()
        command = [str(part) for part in (data.get("flag_command") or [])]
        if not path.startswith("/") or not service or not command:
            continue
        if not flag_rotation.allows_rotation(candidate.parent):
            logger.warning(
                "Lab %s declares a flag render contract but the static value is "
                "still discoverable; refusing to rotate and grading the static "
                "flag.", lab_slug
            )
            return None
        return {
            "service": service,
            "path": path,
            "command": command,
            "owner": str(data.get("flag_owner") or "").strip(),
            "mode": str(data.get("flag_mode") or "write").strip(),
            "static_flag": str(data.get("flag") or "").strip(),
        }
    return None


def _session_flag_env(
    compose_content: str | None, flag_hash: str | None, lab_slug: str | None = None
) -> tuple[dict[str, dict[str, str]], str | None]:
    """Return per-service FLAG env overrides and the generated session flag.

    Only environment variables whose value already hashes to the graded lab
    flag are rotated. Labs that bake the flag into an image or a static file are
    left alone and continue to grade against the shared hash.

    Rotation is refused when the base value also survives somewhere the learner
    can read, because a learner would then find the static value and be denied.
    """
    if not compose_content or not flag_hash:
        return {}, None
    if lab_slug and not flag_rotation.allows_rotation_for_slug(lab_slug):
        logger.info(
            "Lab %s declares a rotating flag but the static value is still "
            "discoverable; grading the static flag instead.", lab_slug
        )
        return {}, None
    try:
        data = yaml.safe_load(compose_content) or {}
    except yaml.YAMLError:
        return {}, None
    if not isinstance(data, dict):
        return {}, None

    matches: list[tuple[str, str, str]] = []
    for service_name, service in (data.get("services") or {}).items():
        if not isinstance(service, dict):
            continue
        environment = service.get("environment")
        entries: list[tuple[str, str]] = []
        if isinstance(environment, dict):
            entries = [(str(key), str(value)) for key, value in environment.items()]
        elif isinstance(environment, list):
            for item in environment:
                if isinstance(item, str) and "=" in item:
                    key, value = item.split("=", 1)
                    entries.append((key, value))
        for key, value in entries:
            if key.upper() != "FLAG" and not key.upper().endswith("_FLAG"):
                continue
            if hashlib.sha256(value.encode()).hexdigest() == flag_hash:
                matches.append((service_name, key, value))

    # A topology node gets OCR_FLAG from the engine, not from compose. The
    # override is applied last, so returning it here makes the node serve the
    # session value instead of the static one.
    topology = data.get("x-ocr-topology")
    if isinstance(topology, dict):
        for node_name, node in (topology.get("nodes") or {}).items():
            if not isinstance(node, dict) or not node.get("flag"):
                continue
            value = str(node["flag"])
            if hashlib.sha256(value.encode()).hexdigest() == flag_hash:
                matches.append(
                    (str(node.get("service") or node_name), "OCR_FLAG", value)
                )

    if not matches:
        return {}, None

    static_value = matches[0][2]
    session_flag = _session_flag_value(static_value)
    env_by_service: dict[str, dict[str, str]] = {}
    for service_name, key, _value in matches:
        env_by_service.setdefault(service_name, {})[key] = session_flag
    return env_by_service, session_flag


def _session_extension(db, user: User | None = None) -> timedelta:
    """One-hour extension scaled by the learner's accommodation."""
    return timedelta(minutes=int(60 * _accommodation_percent(db, user) / 100))


def get_vpn_client_ip(user_id: int, base: str = "10.0.0") -> str:
    """
    Calculate a unique VPN client IP from user_id.

    Supports both 3-octet bases (e.g. "10.0.0" -> 10.0.0.{host}, /24, 244 users)
    and 2-octet bases (e.g. "10.0" -> 10.0.{third}.{host}, /16, ~62k users).

    Avoids .0 (network), .1 (gateway/server), and .255 (broadcast) in the
    host octet by mapping into the 10-254 range (245 usable per /24 slice).
    """
    base_parts = base.split(".")
    usable_per_slice = 245  # 10..254 inclusive
    idx = user_id - 1       # 0-based

    if len(base_parts) >= 3:
        # 3-octet base (e.g. "10.0.0"): single /24 subnet, host = 10..254
        host = (idx % usable_per_slice) + 10
        return f"{base}.{host}"
    else:
        # 2-octet base (e.g. "10.0"): /16 range with multiple /24 slices
        third_octet = (idx // usable_per_slice) % 255
        fourth_octet = (idx % usable_per_slice) + 10
        return f"{base}.{third_octet}.{fourth_octet}"


def vpn_lab_subnet(user_id: int) -> str:
    """Return the student's stable lab /24 in 10.x.y.0/24 form."""
    second_octet, third_octet = get_subnet_id(user_id)
    return f"10.{second_octet}.{third_octet}.0/24"


def vpn_allowed_ips(user_id: int) -> str:
    """Route only the student's own lab /24 through WireGuard.

    The previous broad routes (10.100.0.0/14, 10.104.0.0/13, 10.112.0.0/12,
    10.128.0.0/9) covered every possible lab subnet and hijacked home networks
    in 10.100-10.255. A student only needs their own /24.

    The server's wg0 address is added as a host route so the client-side
    gretap mirror (``remote <server address>``) travels inside the tunnel.
    """
    return f"{vpn_lab_subnet(user_id)},{settings.WG_SERVER_ADDRESS}/32"


def _acquire_vpn_allocator_lock(db: Session) -> None:
    """Serialize VPN IP allocation across uvicorn workers.

    Takes a transaction-scoped Postgres advisory lock, released automatically
    at commit or rollback, so only one worker at a time can run the
    read-probe-insert sequence. Non-Postgres engines (unit tests on SQLite)
    skip the lock and rely on the unique constraint plus retry as the backstop.
    """
    try:
        if db.get_bind().dialect.name == "postgresql":
            from sqlalchemy import text
            db.execute(text("SELECT pg_advisory_xact_lock(hashtext('wireguard_client_ip_alloc'))"))
    except Exception as e:
        logger.warning(f"VPN allocator advisory lock unavailable, relying on unique constraint: {e}")


def allocate_vpn_client_ip(db: Session, user_id: int, base: str = "10.0.0") -> str:
    """Pick a collision-free VPN client IP for a user.

    The deterministic mapping in get_vpn_client_ip is tried first so a user keeps
    a stable address. The mapping wraps once the address space fills, so two
    users can land on the same address; when the first choice is already held by
    another peer, probe forward through the same scheme for the next free one.
    """
    taken = {
        ip for (ip,) in db.query(WireGuardConfig.client_ip)
        .filter(WireGuardConfig.user_id != user_id).all()
        if ip
    }
    span = 245 if len(base.split(".")) >= 3 else 245 * 255
    for offset in range(span):
        candidate = get_vpn_client_ip(user_id + offset, base)
        if candidate not in taken:
            return candidate
    raise HTTPException(
        status_code=status.HTTP_507_INSUFFICIENT_STORAGE,
        detail="VPN address pool exhausted; contact an administrator."
    )


logger = logging.getLogger(__name__)
router = APIRouter()
limiter = create_limiter()


def _client_ip(request: Request) -> str | None:
    """Return the proxy-sanitised client address.

    uvicorn's ProxyHeadersMiddleware already walks X-Forwarded-For in reverse
    and returns the first untrusted hop. Reading the header directly would let
    a learner spoof the audit IP by prepending a value.
    """
    return request.client.host if request.client else None

docker_manager = DockerManager()
wireguard_manager = WireGuardManager(
    api_url=settings.WG_API_URL,
    api_key=settings.WG_API_KEY
)

# Spawn/stop work continues after the HTTP response. asyncio keeps only a weak
# reference to a task, so an unreferenced task can be garbage-collected mid-run;
# hold a strong reference until it finishes and surface any exception instead of
# leaving an "exception was never retrieved" warning.
_background_tasks = set()


def _track_background_task(coro):
    task = asyncio.create_task(coro)
    _background_tasks.add(task)

    def _on_done(finished):
        _background_tasks.discard(finished)
        if finished.cancelled():
            return
        exc = finished.exception()
        if exc is not None:
            logger.error("Background lab task failed", exc_info=exc)

    task.add_done_callback(_on_done)
    return task


@router.get("/")
def get_labs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get available labs for the current user."""
    from app.routers.curriculum import (
        _is_lab_visible,
        get_accessible_exclusive_lab_ids,
    )

    labs = db.query(
        Lab.id,
        Lab.name,
        Lab.slug,
        Lab.visibility,
        Lab.is_active,
        Lab.created_by,
        Lab.category,
    ).filter(Lab.is_active == True).all()
    accessible = get_accessible_exclusive_lab_ids(db, current_user.id)
    visible = [
        lab
        for lab in labs
        if _is_lab_visible(lab, current_user, accessible)
    ]
    return {"labs": [{"id": l.id, "name": l.name, "slug": l.slug} for l in visible]}


@router.post("/spawn/{lab_slug}")
@limiter.limit("10/minute", key_func=user_or_ip_key)
async def spawn_lab(
    lab_slug: str,
    request: Request,
    launch: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Spawn a lab environment for the user"""

    from app.services.lti import verify_launch_grant

    # Check if user already has an active session
    existing_session = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.status.in_(["starting", "running"])
    ).first()

    if existing_session:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have an active lab session. Please stop it first."
        )

    # Find the lab
    lab = db.query(Lab).filter(Lab.slug == lab_slug).first()
    if not lab:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lab '{lab_slug}' not found"
        )

    # A sequential track must not hand out an environment for a lab the
    # student cannot open. The detail endpoint already enforces this; without
    # the same check here a student can burn a session on a locked lab and
    # only discover the lock when the panel refuses to load.
    # The same visibility rule as the exercise list and detail panel. This
    # blocks a course-only, draft, or minor-excluded lab even if the caller
    # knows its slug and skips the UI.
    from app.routers.curriculum import (
        _is_lab_visible,
        get_accessible_exclusive_lab_ids,
        lab_unlocked_for_user,
    )

    lti_bypass = verify_launch_grant(launch, current_user.id, lab.id)
    accessible = get_accessible_exclusive_lab_ids(db, current_user.id)
    if not _is_lab_visible(
        lab,
        current_user,
        accessible,
        course_context=True,
        lti_launch=lti_bypass,
    ):
        raise HTTPException(status_code=404, detail=f"Lab '{lab_slug}' not found")

    if not lti_bypass and not lab_unlocked_for_user(db, current_user, lab):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This lab is locked. Complete previous labs first.",
        )

    # Still preparing? When the installer pre-builds lab images in the
    # background (so the admin gets in fast), a container lab whose image is not
    # built yet cannot spawn. Return a clear "preparing" message instead of a
    # cryptic image-not-found failure. services:{} labs (no image) are never gated.
    _prog = _prebuild_progress()
    if _prog and not _prog.get("complete", True):
        try:
            _comp = yaml.safe_load(lab.compose_file or "") or {}
        except Exception:
            _comp = {}
        if _comp.get("services") and lab_slug not in (_prog.get("done") or []):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This exercise is still being prepared (its environment is "
                       "building in the background). Try again in a few minutes.")

    # Production disables on-demand builds: the deploy pipeline prebuilds every
    # image and a student launch must never start one. Refuse before creating a
    # session when a build-backed image is missing, and record the exact
    # prebuild command for the admin health panel. A Docker check that cannot
    # complete fails open so an inspection problem never blocks a valid launch.
    if not lab_preflight.on_demand_build_allowed():
        missing_services = await asyncio.get_running_loop().run_in_executor(
            None,
            lab_preflight.missing_built_services,
            lab_slug,
            lab.compose_file or "",
            docker_manager.client,
        )
        if missing_services:
            lab_preflight.record_prebuild_required(
                db, lab, current_user.id, _client_ip(request)
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=lab_preflight.STUDENT_PREBUILDING_MESSAGE,
            )

    # Shared-VM labs need /dev/kvm on the host; refuse to spawn a lab whose
    # Windows target cannot exist rather than hand out a broken session
    if getattr(lab, 'requires_kvm', False):
        from app.services.docker_manager import host_kvm_available
        if not host_kvm_available():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "This exercise uses a shared Windows VM, which needs KVM "
                    "hardware virtualization. This server has no /dev/kvm, so "
                    "the exercise is unavailable here."
                )
            )

    # Check if RangeBox was requested (default: true for browser-based desktop)
    body = {}
    try:
        body = await request.json()
    except Exception:
        pass
    rangebox_enabled = body.get("rangebox", False)
    rangebox_image = body.get("rangebox_image", None)  # "kali", "ubuntu", or "remnux"
    # Backward compatibility: clients that pass {"wait": true} get the old
    # blocking behavior where the response arrives once the lab is up.
    wait_for_ready = bool(body.get("wait", False))

    # Session length comes from the operator-tunable setting (was hardcoded 2h)
    # and is scaled by the timed-exercise accommodation percentage.
    session_delta = _session_duration(db, current_user)

    # Create session record
    is_diagnostic = current_user.diagnostic_until and current_user.diagnostic_until > datetime.now(timezone.utc).replace(tzinfo=None)
    session = LabSession(
        user_id=current_user.id,
        lab_id=lab.id,
        status="starting",
        is_diagnostic=bool(is_diagnostic),
        rangebox_enabled=bool(rangebox_enabled),
        started_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + session_delta
    )
    db.add(session)
    try:
        db.commit()
    except IntegrityError:
        # Two launches raced past the check above. The partial unique index
        # (one starting/running session per user) is the invariant.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have an active lab session. Please stop it first.",
        )
    db.refresh(session)

    # Capture everything the background bring-up needs now. The Request object
    # and the request-scoped DB session are not safe to touch after the
    # response is returned, so the task reloads the session row in its own
    # SessionLocal and works from plain captured values.
    from app.database import SessionLocal

    loop = asyncio.get_event_loop()
    session_id = session.id
    user_id = current_user.id
    lab_id = lab.id
    lab_name = lab.name
    compose_content = lab.compose_file or ""
    hostname_entries = []
    if lab.hostnames:
        try:
            parsed = json.loads(lab.hostnames)
            if isinstance(parsed, list):
                hostname_entries = parsed
        except (TypeError, ValueError):
            logger.warning("Could not parse hostnames for lab %s", lab_slug)
    diagnostic = bool(is_diagnostic)
    req_client_ip = _client_ip(request)
    session_flag_env, session_flag = _session_flag_env(
        compose_content, getattr(lab, "flag_hash", None), lab_slug
    )
    render_plan = _flag_render_plan(lab_slug)
    flag_render = None
    if render_plan and not session_flag:
        session_flag = _render_flag_for_plan(render_plan)
        flag_render = {**render_plan, "flag": session_flag}

    async def bring_up_lab():
        """Bring up the lab environment and record the outcome on the session row.

        Runs the blocking docker compose work in the default thread pool so the
        event loop stays free. All progress lands in lab_sessions.status
        (starting -> running or error), which any worker can read, so the
        frontend polls GET /spawn-status/{session_id} regardless of which
        uvicorn worker handled the spawn.

        Database sessions are opened only to read or write the row. A pooled
        connection must never be held across the Docker work: a slow image pull
        would pin a connection for minutes and exhaust the pool for every other
        page in the single-worker deployment.
        """
        bg_db = SessionLocal()
        try:
            if not bg_db.query(LabSession).filter(LabSession.id == session_id).first():
                logger.warning(f"Session {session_id} not found during background spawn of {lab_slug}")
                return
        finally:
            bg_db.close()

        rangebox_spawned = False
        rangebox_disabled = False
        try:
            # All labs (with or without services) go through create_lab_environment.
            # It creates ONE network per user+lab and connects both the lab's own
            # Docker services AND any x-ocr-shared-containers to it.
            result = await loop.run_in_executor(
                None,
                lambda: docker_manager.create_lab_environment(
                    user_id=user_id,
                    lab_slug=lab_slug,
                    compose_content=compose_content,
                    hostname_entries=hostname_entries,
                    session_flag_env=session_flag_env,
                    flag_render=flag_render,
                ),
            )

            # Spawn RangeBox container if requested (also in thread pool)
            if rangebox_enabled:
                network_name = f"lab_{user_id}_{lab_slug}"

                def spawn_rangebox_locked():
                    with rangebox_spawn_lock():
                        return docker_manager.spawn_rangebox(
                            user_id=user_id,
                            lab_slug=lab_slug,
                            network_name=network_name,
                            image=rangebox_image,
                        )

                try:
                    rangebox_id = await loop.run_in_executor(
                        None,
                        spawn_rangebox_locked,
                    )
                except RangeBoxCapacityError as e:
                    # Lab itself is up, so only RangeBox gets disabled
                    logger.warning(f"RangeBox capacity reached for lab {lab_slug}: {e}")
                    rangebox_id = None
                rangebox_spawned = rangebox_id is not None
                if not rangebox_spawned:
                    logger.warning(f"RangeBox failed to spawn for lab {lab_slug}, continuing without it")
                    rangebox_disabled = True

        except Exception as e:
            logger.error(f"Failed to spawn lab {lab_slug}: {e}", exc_info=True)
            # Tear down whatever partially came up so no orphaned network or
            # containers block the user's next spawn attempt.
            try:
                await loop.run_in_executor(
                    None, docker_manager.destroy_lab_environment, user_id, lab_slug,
                )
            except Exception as teardown_err:
                logger.warning(f"Teardown after failed spawn of {lab_slug} was incomplete: {teardown_err}")
            bg_db = SessionLocal()
            try:
                bg_session = bg_db.query(LabSession).filter(LabSession.id == session_id).first()
                if bg_session:
                    bg_session.status = "error"
                    bg_db.commit()
            except Exception:
                pass
            finally:
                bg_db.close()
            return

        bg_db = SessionLocal()
        try:
            bg_session = bg_db.query(LabSession).filter(LabSession.id == session_id).first()
            if bg_session:
                bg_session.network_id = result.get("network_id", f"lab_{user_id}_{lab_slug}")
                second_octet, third_octet = get_subnet_id(user_id, lab_slug)
                bg_session.network_subnet = result.get("subnet", f"10.{second_octet}.{third_octet}.0/24")
                if rangebox_disabled:
                    bg_session.rangebox_enabled = False
                if session_flag:
                    bg_session.seeded_flag_hash = hashlib.sha256(
                        session_flag.encode()
                    ).hexdigest()
                bg_session.status = "running"
                bg_db.commit()

                log_activity(bg_db, EventTypes.LAB_STARTED,
                             actor_id=user_id, target_type="lab",
                             target_id=lab_id, target_label=lab_name,
                             detail={"source": "diagnostic", "rangebox": rangebox_spawned} if diagnostic else {"rangebox": rangebox_spawned},
                             ip_address=req_client_ip)
                bg_db.commit()
        finally:
            bg_db.close()

        logger.info(f"Lab {lab_slug} spawned for user {user_id} (rangebox={rangebox_spawned})")

    if wait_for_ready:
        # Legacy blocking path: hold the request open until the lab is up
        await bring_up_lab()
        db.refresh(session)
        if session.status != "running":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to start lab environment. Please try again or contact an administrator."
            )
        return {
            "message": "Lab environment started",
            "session_id": session.id,
            "lab_slug": lab_slug,
            "status": session.status,
            "network_id": session.network_id,
            "network_subnet": session.network_subnet,
            "rangebox_enabled": session.rangebox_enabled,
            "expires_at": session.expires_at.isoformat() + "Z" if session.expires_at else None
        }

    # Default path: kick the bring-up off in the background and return at once.
    # The frontend polls GET /api/labs/spawn-status/{session_id} until the
    # status field leaves "starting".
    _track_background_task(bring_up_lab())

    return {
        "message": "Lab environment starting",
        "session_id": session.id,
        "lab_slug": lab_slug,
        "status": "starting",
        "rangebox_enabled": session.rangebox_enabled,
        "expires_at": session.expires_at.isoformat() + "Z" if session.expires_at else None,
        "status_url": f"/api/labs/spawn-status/{session.id}"
    }


@router.get("/spawn-status/{session_id}")
async def get_spawn_status(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Poll the spawn progress of a lab session.

    The status field moves starting -> running on success or starting -> error
    on failure. Status lives on the lab_sessions row, so the answer is correct
    no matter which worker ran the background bring-up.
    """
    session = db.query(LabSession).filter(LabSession.id == session_id).first()
    is_privileged = current_user.role in ("admin", "instructor")
    if not session or (session.user_id != current_user.id and not is_privileged):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lab session not found"
        )

    lab = db.query(Lab).filter(Lab.id == session.lab_id).first()

    # If a launch failed because the image was not prebuilt, give the waiting
    # student the same plain-language message the spawn pre-flight uses instead
    # of the generic "environment hit an error" banner. Only inspect Docker for
    # a session that actually errored, so normal polling stays cheap.
    error_detail = None
    if (
        session.status == "error"
        and lab is not None
        and not lab_preflight.on_demand_build_allowed()
    ):
        missing = await asyncio.get_running_loop().run_in_executor(
            None,
            lab_preflight.missing_built_services,
            lab.slug,
            lab.compose_file or "",
            docker_manager.client,
        )
        if missing:
            error_detail = lab_preflight.STUDENT_PREBUILDING_MESSAGE

    return {
        "session_id": session.id,
        "lab_id": session.lab_id,
        "lab_slug": lab.slug if lab else None,
        "status": session.status,
        "error": error_detail,
        "network_id": session.network_id,
        "network_subnet": session.network_subnet,
        "rangebox_enabled": session.rangebox_enabled,
        "started_at": session.started_at.isoformat() if session.started_at else None,
        "expires_at": (session.expires_at.isoformat() + "Z") if session.expires_at else None,
        "is_paused": session.paused_at is not None,
        "paused_at": session.paused_at.isoformat() if session.paused_at else None,
        "paused_seconds": int(session.paused_seconds or 0),
        "pause_reason": session.pause_reason,
    }


@router.get("/prebuild-status")
def prebuild_status(current_user: User = Depends(get_current_active_user)):
    """Background lab-prebuild progress for the 'still preparing' banner."""
    prog = _prebuild_progress()
    if not prog:
        return {"active": False}
    return {
        "active": not prog.get("complete", True),
        "total": prog.get("total", 0),
        "done": prog.get("done_count", 0),
        "building": prog.get("building", ""),
    }


@router.post("/stop")
async def stop_lab(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Stop the user's active lab session"""
    
    # Find active session
    session = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.status.in_(["starting", "running"])
    ).first()
    
    if not session:
        # Idempotent stop: a second click, or a stop after auto-stop on
        # completion, is not an error.
        return {"message": "No active lab session"}
    
    lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
    lab_slug = lab.slug if lab else "unknown"
    
    # Mark as stopping immediately to prevent duplicate stop requests
    session.status = "stopping"
    db.commit()
    db.refresh(session)
    
    # Run cleanup in background to avoid blocking
    from concurrent.futures import ThreadPoolExecutor
    from app.database import SessionLocal

    uses_shared = False

    async def cleanup_lab():
        # Decide with a short-lived session, then release the pooled connection
        # before the Docker teardown. Teardown can take a minute; holding the
        # connection starves every other request in the single-worker process.
        bg_db = SessionLocal()
        try:
            # Reload session in new DB context
            bg_session = bg_db.query(LabSession).filter(LabSession.id == session.id).first()
            if not bg_session:
                logger.warning(f"Session {session.id} not found in background cleanup")
                return

            # A rapid stop-then-relaunch can create a newer session for the
            # same lab before this cleanup runs. The newer session owns the
            # network and RangeBox, so tearing them down here would remove the
            # environment that just started and silently downgrade it to
            # VPN-only. Mark the old row stopped and leave the live
            # environment alone.
            newer_session = bg_db.query(LabSession).filter(
                LabSession.user_id == current_user.id,
                LabSession.lab_id == session.lab_id,
                LabSession.id > session.id,
                LabSession.status.in_(["starting", "running"]),
            ).first()
            if newer_session:
                logger.info(
                    "Skipping teardown for session %s because session %s owns the environment",
                    session.id,
                    newer_session.id,
                )
                bg_session.status = "stopped"
                bg_db.commit()
                return
        finally:
            bg_db.close()

        try:
            # Run the blocking Docker cleanup in a thread pool
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor() as executor:
                if uses_shared:
                    # Partial teardown: keep the bridge network intact
                    await loop.run_in_executor(
                        executor,
                        docker_manager.cleanup_exercise_containers,
                        current_user.id,
                        lab_slug
                    )
                else:
                    # Non-shared lab: full teardown
                    await loop.run_in_executor(
                        executor,
                        docker_manager.destroy_lab_environment,
                        current_user.id,
                        lab_slug
                    )

            # Update session status after cleanup
            bg_db = SessionLocal()
            try:
                bg_session = bg_db.query(LabSession).filter(LabSession.id == session.id).first()
                if bg_session:
                    bg_session.status = "stopped"
                    bg_db.commit()
            finally:
                bg_db.close()
            logger.info(f"Lab {lab_slug} stopped for user {current_user.id} (shared={uses_shared})")
        except Exception as e:
            logger.error(f"Failed to stop lab {lab_slug}: {e}")
            # Still mark as stopped even if cleanup failed
            bg_db = SessionLocal()
            try:
                bg_session = bg_db.query(LabSession).filter(LabSession.id == session.id).first()
                if bg_session:
                    bg_session.status = "stopped"
                    bg_db.commit()
            except Exception:
                pass
            finally:
                bg_db.close()

    # Start cleanup in background (fire and forget)
    _track_background_task(cleanup_lab())

    client_ip = _client_ip(request)
    is_diagnostic = current_user.diagnostic_until and current_user.diagnostic_until > datetime.now(timezone.utc).replace(tzinfo=None)
    log_activity(db, EventTypes.LAB_STOPPED,
                  actor_id=current_user.id, target_type="lab",
                  target_id=session.lab_id, target_label=lab_slug,
                  detail={"source": "diagnostic"} if is_diagnostic else None,
                  ip_address=client_ip)

    # Return immediately
    return {"message": "Lab stop initiated. Cleanup in progress."}


@router.post("/extend")
def extend_lab_session(
    session_id: int | None = Query(default=None, description="Target lab session id (defaults to the first running session)."),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Extend the user's active lab session by 1 hour.

    When ``session_id`` is supplied, only that session (owned by the caller) is
    extended, so a learner with more than one running lab cannot extend the
    wrong one.
    """
    query = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.status == "running",
    )
    if session_id is not None:
        query = query.filter(LabSession.id == session_id)
    session = query.first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active lab session found"
        )
    
    # Extend by 1 hour, scaled by the accommodation percentage.
    extension = _session_extension(db, current_user)
    if session.expires_at:
        expires_at = session.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        session.expires_at = expires_at + extension
    else:
        session.expires_at = datetime.now(timezone.utc) + extension
    
    db.commit()
    
    logger.info(f"Extended lab session {session.id} for user {current_user.id}")
    
    return {
        "message": "Session extended by 1 hour",
        "expires_at": session.expires_at.isoformat() + "Z" if session.expires_at else None
    }


def _session_pause_payload(session: LabSession) -> dict:
    now = datetime.now(timezone.utc)
    expires = session.expires_at
    if expires is not None and expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    paused_at = session.paused_at
    if paused_at is not None and paused_at.tzinfo is None:
        paused_at = paused_at.replace(tzinfo=timezone.utc)
    remaining = 0
    if expires:
        base = paused_at or now
        remaining = max(0, int((expires - base).total_seconds()))
    return {
        "session_id": session.id,
        "status": session.status,
        "is_paused": paused_at is not None,
        "paused_at": paused_at.isoformat() if paused_at else None,
        "paused_seconds": int(session.paused_seconds or 0),
        "pause_reason": session.pause_reason,
        "expires_at": expires.isoformat() if expires else None,
        "time_remaining_seconds": remaining,
    }


class PauseRequest(BaseModel):
    reason: str = Field(..., max_length=500)


@router.post("/pause")
def pause_lab_session(
    payload: PauseRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Pause the learner's clock; the session stays running and is not reaped."""
    session = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.status == "running",
    ).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active lab session found",
        )
    reason = (payload.reason or "").strip()
    if len(reason) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A short reason is required to pause the clock.",
        )
    if session.paused_at is None:
        session.paused_at = datetime.now(timezone.utc)
        session.pause_reason = reason
        log_activity(
            db,
            EventTypes.LAB_PAUSED,
            actor_id=current_user.id,
            target_type="lab",
            target_id=session.lab_id,
            detail={"reason": reason},
            ip_address=_client_ip(request),
            commit=False,
        )
        db.commit()
        db.refresh(session)
    return _session_pause_payload(session)


@router.post("/resume")
def resume_lab_session(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Resume a paused session and credit the paused time to its expiry."""
    session = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.status == "running",
    ).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active lab session found",
        )
    if session.paused_at is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This session is not paused.",
        )
    now = datetime.now(timezone.utc)
    paused_at = session.paused_at
    if paused_at.tzinfo is None:
        paused_at = paused_at.replace(tzinfo=timezone.utc)
    paused_for = max(timedelta(0), now - paused_at)
    session.paused_seconds = int(session.paused_seconds or 0) + int(
        paused_for.total_seconds()
    )
    if session.expires_at:
        expires = session.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        session.expires_at = expires + paused_for
    session.paused_at = None
    session.pause_reason = None
    log_activity(
        db,
        EventTypes.LAB_RESUMED,
        actor_id=current_user.id,
        target_type="lab",
        target_id=session.lab_id,
        detail={"paused_seconds": session.paused_seconds},
        ip_address=_client_ip(request),
        commit=False,
    )
    db.commit()
    db.refresh(session)
    return _session_pause_payload(session)


@router.get("/active")
def get_active_lab(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get the user's active lab session"""
    
    session = db.query(LabSession).filter(
        LabSession.user_id == current_user.id,
        LabSession.status == "running"
    ).first()
    
    if not session:
        return {"active_session": None}
    
    lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
    
    return {
        "active_session": {
            "id": session.id,
            "lab_id": session.lab_id,
            "lab_slug": lab.slug if lab else None,
            "lab_name": lab.name if lab else None,
            "status": session.status,
            "network_id": session.network_id,
            "network_subnet": session.network_subnet,
            "rangebox_enabled": session.rangebox_enabled,
            "started_at": session.started_at.isoformat() if session.started_at else None,
            "expires_at": (session.expires_at.isoformat() + "Z") if session.expires_at else None
        }
    }


# ==================== VPN Configuration ====================

def vpn_is_enabled(db: Session) -> bool:
    """Whether VPN access is turned on for the platform (Admin > Settings > VPN).

    Read uncached: this gates handing out a working VPN credential, and the
    settings cache is per worker, so a cached read would keep serving configs on
    most workers for up to the cache TTL after an admin switched VPN off.

    Defaults to on so an install that predates the setting keeps working.
    """
    raw = settings_service.get_setting_fresh(db, "vpn_enabled", "true") or "true"
    return raw.strip().lower() in ("true", "1", "yes")


@router.get("/vpn-config", response_class=PlainTextResponse)
async def get_vpn_config(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    _not_impersonating: User = Depends(enforce_not_impersonating),
):
    """Get or generate WireGuard VPN configuration - routes the student's lab /24"""
    # An admin who turns VPN off expects it off, so refuse here rather than only
    # hiding the button: this endpoint provisions a real peer and hands back a
    # working credential, and it is reachable directly.
    if not vpn_is_enabled(db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="VPN access is disabled on this platform. Use the RangeBox to reach your labs from the browser.",
        )
    imp = is_impersonating(current_user)
    wg_config = db.query(WireGuardConfig).filter(
        WireGuardConfig.user_id == current_user.id
    ).first()

    if not wg_config:
        # Read-only "View As": this GET has side effects (keypair + live peer),
        # which the verb-based impersonation middleware does not catch. Refuse to
        # provision on the student's behalf while impersonating.
        if imp:
            raise HTTPException(status_code=403, detail="Read-only: cannot provision a VPN config while viewing as another user")
        # Generate new keypair and config
        private_key, public_key = wireguard_manager.generate_keypair()

        # Encrypt private key before storing if encryption is configured
        stored_private_key = private_key
        try:
            if settings.WG_ENCRYPTION_KEY:
                stored_private_key = encrypt_private_key(private_key)
                logger.debug(f"Encrypted WireGuard private key for user {current_user.id}")
        except Exception as e:
            logger.warning(f"WireGuard key encryption not available: {e}")

        # Race-safe allocation: the check-then-insert below runs on many
        # workers at once, so two users could otherwise be handed the same
        # client_ip. Defense is layered: a Postgres advisory lock serializes
        # the whole probe+insert, and the unique constraints on client_ip and
        # user_id turn any remaining race into an IntegrityError that gets
        # retried with a fresh probe.
        from sqlalchemy.exc import IntegrityError
        max_alloc_attempts = 5
        for attempt in range(max_alloc_attempts):
            _acquire_vpn_allocator_lock(db)
            client_ip = allocate_vpn_client_ip(db, current_user.id, settings.WG_CLIENT_BASE)
            wg_config = WireGuardConfig(
                user_id=current_user.id,
                private_key=stored_private_key,
                public_key=public_key,
                client_ip=client_ip
            )
            db.add(wg_config)
            try:
                db.commit()
                break
            except IntegrityError:
                db.rollback()
                # Either another worker took this client_ip, or a concurrent
                # request already created THIS user's config (user_id is
                # unique too). Reuse the existing row when present, otherwise
                # probe again for a free address.
                wg_config = db.query(WireGuardConfig).filter(
                    WireGuardConfig.user_id == current_user.id
                ).first()
                if wg_config:
                    break
                logger.warning(
                    f"VPN client_ip {client_ip} lost to a concurrent allocation "
                    f"(attempt {attempt + 1}/{max_alloc_attempts}), retrying"
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not allocate a VPN address. Please try again."
            )
    
    # Auto-register peer with Peer Manager if not already registered (skip while
    # impersonating: read-only View As must not register a peer for the student).
    if not current_user.vpn_registered and not imp:
        try:
            success = wireguard_manager.sync_peer(wg_config.public_key, wg_config.client_ip)
            if success:
                current_user.vpn_registered = True
                db.commit()
                logger.info(f"Auto-registered VPN peer for user {current_user.username}")
        except Exception as e:
            logger.error(f"Failed to auto-register VPN peer: {e}")
            # Don't fail the request - user can still get config, admin can sync later
    
    # Decrypt private key if it's encrypted
    private_key_for_config = wg_config.private_key
    if is_encrypted(wg_config.private_key):
        try:
            private_key_for_config = decrypt_private_key(wg_config.private_key)
        except Exception as e:
            logger.error(f"Failed to decrypt WireGuard private key: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate VPN configuration"
            )
    
    # Route only the student's own stable lab /24. The previous broad routes
    # (10.100/14, 10.104/13, 10.112/12, 10.128/9) covered every possible lab
    # subnet and hijacked home networks in 10.100-10.255. A shared container is
    # attached to the session network during a lab, so it remains reachable
    # through the same /24.
    # 10.50.0.0/16 (standalone RangeBox pool) is intentionally NOT routed: the
    # RangeBox is browser/noVNC only (proxied via the backend), never reached
    # from a VPN peer, so pushing it would only hijack a student's home LAN if
    # they happen to use 10.50.x.x at home.
    # Prefer DB settings (editable via admin UI) over .env values
    vpn_endpoint = settings_service.get_setting(db, "vpn_endpoint") or settings.WG_SERVER_ENDPOINT
    vpn_pubkey = settings_service.get_setting(db, "vpn_public_key") or settings.WG_SERVER_PUBLIC_KEY

    # Check if WebSocket tunnel mode is enabled (for Cloudflare Tunnel deployments)
    wstunnel_enabled = settings_service.get_setting(db, "vpn_wstunnel_enabled", "false").lower() == "true"
    wstunnel_url = settings_service.get_setting(db, "vpn_wstunnel_url", "") if wstunnel_enabled else None

    # Derive platform base URL for self-hosted binary downloads
    # Uses the Host header from the request (e.g. "labs.attackanddefend.com")
    # Always use HTTPS — real deployments sit behind Cloudflare/TLS termination
    platform_host = request.headers.get("x-forwarded-host") or request.headers.get("host", "")
    platform_base_url = f"https://{platform_host}" if platform_host else None

    try:
        config_content = wireguard_manager.generate_client_config(
            private_key=private_key_for_config,
            client_ip=wg_config.client_ip,
            server_public_key=vpn_pubkey,
            server_endpoint=vpn_endpoint,
            allowed_ips=vpn_allowed_ips(current_user.id),
            wstunnel_url=wstunnel_url if wstunnel_url else None,
            platform_base_url=platform_base_url
        )
    except ValueError as exc:
        logger.error(
            "Refusing to generate a WireGuard config for user %s: %s",
            current_user.id,
            exc,
        )
        raise HTTPException(
            status_code=500,
            detail="VPN configuration is invalid. Contact an administrator.",
        ) from exc

    log_activity(db, EventTypes.VPN_DOWNLOADED,
                  actor_id=current_user.id, target_type="user",
                  target_id=current_user.id, target_label=current_user.username)

    return config_content


@router.get("/vpn-config/qr")
async def get_vpn_config_qr(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the user's WireGuard config as a QR code image.

    WireGuard mobile apps can import a tunnel by scanning the full config. The
    image contains the user's private key, so it is generated on demand and
    marked no-store. The web UI reveals it only after an explicit click.
    """
    import io
    import qrcode

    config_content = await get_vpn_config(request, db, current_user)
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=6,
        border=2,
    )
    qr.add_data(config_content)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return Response(
        content=buffer.getvalue(),
        media_type="image/png",
        headers={"Cache-Control": "no-store"},
    )


@router.get("/vpn-status")
def get_vpn_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get VPN registration status for current user - checks Peer Manager directly"""
    # Carries the platform-wide VPN switch to the student UI. The settings API is
    # admin-only, so this is where a student's dashboard learns VPN is turned off
    # and stops offering a config it would be refused.
    enabled = vpn_is_enabled(db)

    wg_config = db.query(WireGuardConfig).filter(
        WireGuardConfig.user_id == current_user.id
    ).first()

    if not wg_config:
        return {
            "enabled": enabled,
            "has_config": False,
            "vpn_registered": False,
            "client_ip": None
        }
    
    # Check Peer Manager directly to see if peer is registered and connected
    actually_registered = False
    actually_connected = False
    if wg_config.public_key:
        try:
            actually_registered = wireguard_manager.peer_exists(wg_config.public_key)
            
            # Check if peer is actively connected (has recent handshake)
            if actually_registered:
                actually_connected = wireguard_manager.is_peer_connected(wg_config.public_key)
            
            # Sync database flag if it's out of sync
            if actually_registered != current_user.vpn_registered:
                current_user.vpn_registered = actually_registered
                db.commit()
                logger.info(f"Synced VPN registration status for user {current_user.username}: {actually_registered}")
        except Exception as e:
            logger.warning(f"Could not verify peer status with Peer Manager: {e}")
            # Fall back to database flag if Peer Manager check fails
            actually_registered = current_user.vpn_registered
            actually_connected = False
    
    return {
        "enabled": enabled,
        "has_config": True,
        "vpn_registered": actually_registered,
        "vpn_connected": actually_connected,  # New field for actual connection status
        "client_ip": wg_config.client_ip
    }






def get_track_for_lab(db: Session, lab: Lab):
    """Get the track_id for a lab via lab.level.track. Returns None if unavailable."""
    if not lab or not lab.level_id:
        return None
    from app.models import Level
    level = db.query(Level).filter(Level.id == lab.level_id).first()
    if level and level.track_id:
        return level.track_id
    return None
