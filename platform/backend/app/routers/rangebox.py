"""
RangeBox routes — browser-based Kali attack desktop via noVNC.

Provides WebSocket proxy between the browser's noVNC client and the
RangeBox container's websockify server. Authentication is handled here
so the VNC server inside the container needs no password.
"""

import asyncio
import json
import logging
import time
import urllib.error
import urllib.request

from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect, Query, status
from starlette.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.auth import get_current_active_user, create_ws_ticket, validate_ws_ticket
from app.models import User, Lab, LabSession, LabCompletion, CourseEnrollment, CourseLabAssignment
from app.services.docker_manager import DockerManager, RangeBoxCapacityError, RangeBoxImageUnavailableError, rangebox_spawn_lock
from app.services.network_validation import require_ip_literal
from app.ratelimit import create_limiter, user_or_ip_key
from app.services import rangebox_queue as launch_queue

# A learner arriving while the pool is full waits for a slot rather than being
# refused outright. The wait is bounded and the refusal is truthful: 503 with
# Retry-After and the current usage, so the page can count down.
CAPACITY_WAIT_SECONDS = 20
CAPACITY_RETRY_AFTER_SECONDS = 5
logger = logging.getLogger(__name__)
router = APIRouter()
limiter = create_limiter()

docker_manager = DockerManager()


# ─── Helper: authenticate WebSocket connections ──────────────────────
def _authenticate_ws(token: str) -> tuple[int | None, bool]:
    """
    Validate a single-use WebSocket ticket and return
    ``(user_id, is_impersonating)``, or ``(None, False)`` on failure.
    Short-lived tickets prevent JWTs from leaking into logs and browser history;
    raw ?token= JWTs are no longer accepted.

    Tickets are minted via a POST the impersonation middleware blocks, so a
    ticket is never an impersonation session (the second tuple item is kept for
    the relay handlers' read-only guard). The account is re-checked with the
    same active/approved/locked rules as the HTTP path.
    """
    user_id = validate_ws_ticket(token)
    if user_id is None:
        return None, False

    from app.database import SessionLocal
    from app.models import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            return None, False
        if hasattr(user, "is_active") and not user.is_active:
            return None, False
        if not user.is_approved or user.is_locked:
            return None, False
        return user.id, False
    finally:
        db.close()


# ─── WebSocket ticket endpoint ─────────────────────────────────────

@router.post("/ws-ticket")
def get_ws_ticket(
    current_user: User = Depends(get_current_active_user),
):
    """Exchange a JWT for a short-lived, single-use WebSocket ticket.
    The ticket replaces the JWT in WebSocket URLs to prevent token leakage."""
    ticket = create_ws_ticket(current_user.id)
    return {"ticket": ticket}


def _detect_rangebox_transport(rangebox_ip: str | None) -> str | None:
    """Return the browser-desktop transport used by a RangeBox container.

    Older images serve noVNC through websockify. KasmVNC images serve their
    own web client and speak the KasmVNC protocol, which the bundled noVNC
    client cannot drive. Probing the title keeps mixed image versions working
    during a rolling rebuild instead of assuming a global setting.

    ``None`` means the probe could not reach the container yet; the caller
    should retry rather than guess a client that may not accept input.
    """
    if not rangebox_ip:
        return None
    # The address comes from container attributes and is placed in a URL, so a
    # corrupt value could steer the request at an arbitrary host. Accept only a
    # bare IP literal; anything else is reported as "not reachable yet".
    try:
        rangebox_ip = require_ip_literal(rangebox_ip, label="RangeBox address")
    except ValueError as exc:
        logger.warning("Refusing RangeBox transport probe: %s", exc)
        return None
    url = f"http://{rangebox_ip}:{docker_manager.RANGEBOX_NOVNC_PORT}/vnc.html"
    try:
        with urllib.request.urlopen(url, timeout=1.5) as response:
            body = response.read(4096).decode("utf-8", "ignore")
    except (urllib.error.URLError, TimeoutError, OSError):
        return None
    return "kasm" if "KasmVNC" in body else "novnc"


@router.get("/transport")
def rangebox_transport(
    session_id: int | None = Query(default=None),
    standalone: bool = Query(default=False),
    admin_target_user_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Report which browser-desktop client the running RangeBox expects."""
    rangebox_ip: str | None = None

    if admin_target_user_id is not None:
        if current_user.role != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")
        if session_id is None:
            raise HTTPException(status_code=400, detail="session_id is required")
        session = (
            db.query(LabSession)
            .filter(
                LabSession.id == session_id,
                LabSession.user_id == admin_target_user_id,
                LabSession.status == "running",
            )
            .first()
        )
        if session is None:
            raise HTTPException(status_code=404, detail="No active session for target user")
        lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
        lab_slug = lab.slug if lab else "unknown"
        if session.rangebox_enabled:
            status = docker_manager.get_rangebox_status(
                admin_target_user_id,
                lab_slug,
                include_stats=False,
            )
            if status.get("status") == "running":
                rangebox_ip = docker_manager.get_rangebox_ip(
                    admin_target_user_id, lab_slug
                )
        if not rangebox_ip:
            status = docker_manager.get_standalone_rangebox_status(
                admin_target_user_id, include_stats=False
            )
            if status.get("status") == "running":
                rangebox_ip = docker_manager.get_standalone_rangebox_ip(
                    admin_target_user_id
                )
    elif standalone:
        rangebox_ip = docker_manager.get_standalone_rangebox_ip(current_user.id)
    elif session_id is not None:
        session = (
            db.query(LabSession)
            .filter(
                LabSession.id == session_id,
                LabSession.user_id == current_user.id,
                LabSession.status == "running",
            )
            .first()
        )
        if session is None:
            raise HTTPException(status_code=404, detail="No active session")
        if not session.rangebox_enabled:
            raise HTTPException(status_code=400, detail="RangeBox not enabled for this session")
        lab_slug = session.lab.slug if session.lab else "unknown"
        rangebox_ip = docker_manager.get_rangebox_ip(current_user.id, lab_slug)
    else:
        raise HTTPException(
            status_code=400,
            detail="session_id, standalone, or admin_target_user_id is required",
        )

    if not rangebox_ip:
        raise HTTPException(status_code=404, detail="RangeBox is not running")

    return {
        "transport": _detect_rangebox_transport(rangebox_ip),
        "web_port": docker_manager.RANGEBOX_NOVNC_PORT,
    }


# ─── Standalone RangeBox (not tied to a lab session) ───────────────
# NOTE: These MUST be defined before /{session_id}/... routes,
# otherwise FastAPI matches "standalone" as a session_id int and returns 422.

@router.get("/capacity")
def rangebox_capacity(
    current_user: User = Depends(get_current_active_user),
):
    """Return current and maximum RangeBox capacity."""
    running = docker_manager._count_running_rangeboxes()
    maximum = docker_manager.MAX_CONCURRENT_RANGEBOXES
    return {
        "running": running,
        "max": maximum,
        "available": (
            running < maximum
            and docker_manager.has_rangebox_memory_headroom()
            and docker_manager.has_rangebox_disk_headroom()
        ),
        # Which desktop images are actually installed. A false entry lets the
        # UI disable that option instead of offering a launch that must fail.
        "images": docker_manager.rangebox_image_availability(),
    }


@router.post("/standalone/launch")
@limiter.limit("10/minute", key_func=user_or_ip_key)
async def standalone_rangebox_launch(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    image: str = Query(default=None, description="Image shorthand: 'kali', 'ubuntu', or 'remnux'"),
):
    """Launch a standalone RangeBox (not tied to any lab session).

    A learner arriving while the pool is full waits briefly for a slot instead
    of being refused outright: the capacity check runs again inside the spawn
    lock every second for up to CAPACITY_WAIT_SECONDS. That absorbs a class
    arriving together without inventing a scheduler or pre-warming containers.
    """
    # A queue exists only while someone is waiting: it keeps the order that the
    # bounded hold alone cannot. Joining and polling are separate endpoints.
    queue_state = launch_queue.status(str(current_user.id))
    if queue_state["queued"] and not launch_queue.claim(str(current_user.id)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"queued": True, **queue_state},
        )

    deadline = time.monotonic() + CAPACITY_WAIT_SECONDS
    def _spawn_standalone():
        with rangebox_spawn_lock():
            return docker_manager.spawn_standalone_rangebox(
                current_user.id, image=image, username=current_user.username
            )

    while True:
        try:
            result = await run_in_threadpool(_spawn_standalone)
            break
        except RangeBoxCapacityError as e:
            if time.monotonic() >= deadline:
                running = await run_in_threadpool(docker_manager._count_running_rangeboxes)
                maximum = docker_manager.MAX_CONCURRENT_RANGEBOXES
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail={
                        "message": str(e),
                        "in_use": running,
                        "max": maximum,
                        "retry_after": CAPACITY_RETRY_AFTER_SECONDS,
                    },
                    headers={"Retry-After": str(CAPACITY_RETRY_AFTER_SECONDS)},
                )
            await asyncio.sleep(1.0)
        except RangeBoxImageUnavailableError as e:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"{e}. An administrator must build it on this server before "
                    "it can be used."
                ),
            )
    launch_queue.leave(str(current_user.id))

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to launch standalone RangeBox",
        )

    # Auto-bridge if admin has an active impersonation session
    if current_user.role == "admin":
        from app.routers.admin import _admin_impersonation
        imp = _admin_impersonation.get(current_user.id)
        if imp:
            await run_in_threadpool(
                docker_manager.bridge_standalone_rangebox_to_lab,
                current_user.id, imp["lab_slug"], imp["user_id"],
            )

    return {
        "message": "Standalone RangeBox launched",
        "container_id": result,
        "ip": await run_in_threadpool(
            docker_manager.get_standalone_rangebox_ip, current_user.id
        ),
    }


@router.get("/standalone/queue")
def standalone_queue_status(
    current_user: User = Depends(get_current_active_user),
):
    """This learner's place in the launch line, if any."""
    return launch_queue.status(str(current_user.id))


@router.post("/standalone/queue")
def standalone_queue_join(
    current_user: User = Depends(get_current_active_user),
):
    """Take a place in the launch line. Refused when the line is full."""
    try:
        return launch_queue.join(str(current_user.id))
    except launch_queue.QueueFull as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


@router.delete("/standalone/queue")
def standalone_queue_leave(
    current_user: User = Depends(get_current_active_user),
):
    """Leave the line: closing the page, or giving up."""
    return launch_queue.leave(str(current_user.id))


@router.delete("/standalone/destroy")
def standalone_rangebox_destroy(
    current_user: User = Depends(get_current_active_user),
):
    """Stop and remove the standalone RangeBox."""
    docker_manager.destroy_standalone_rangebox(current_user.id)
    return {"message": "Standalone RangeBox destroyed"}


@router.get("/standalone/status")
def standalone_rangebox_status(
    current_user: User = Depends(get_current_active_user),
):
    """Get standalone RangeBox container status."""
    return docker_manager.get_standalone_rangebox_status(current_user.id)


@router.websocket("/standalone/vnc")
async def standalone_rangebox_vnc_proxy(
    websocket: WebSocket,
    token: str = Query(default=""),
):
    """
    Bidirectional WebSocket proxy for standalone RangeBox VNC.
    Auth: single-use WebSocket ticket passed as ?token= query parameter.
    """
    if not token:
        await websocket.close(code=4401, reason="Missing token")
        return

    user_id, ws_imp = _authenticate_ws(token)
    if user_id is None:
        await websocket.close(code=4401, reason="Invalid token")
        return
    if ws_imp:
        await websocket.close(code=4403, reason="Impersonation is read-only")
        return

    rangebox_ip = await run_in_threadpool(docker_manager.get_standalone_rangebox_ip, user_id)
    rangebox_ws_url = f"ws://{rangebox_ip}:{docker_manager.RANGEBOX_NOVNC_PORT}/websockify"

    try:
        import aiohttp
    except ImportError:
        logger.error("aiohttp is required for RangeBox WebSocket proxy")
        await websocket.close(code=4500, reason="Server configuration error")
        return

    await websocket.accept(subprotocol="binary")

    try:
        async with aiohttp.ClientSession() as http_session:
            async with http_session.ws_connect(
                rangebox_ws_url,
                headers={"Origin": f"http://{rangebox_ip}:{docker_manager.RANGEBOX_NOVNC_PORT}"},
                protocols=["binary"],
                max_msg_size=16 * 1024 * 1024,
            ) as upstream:

                async def browser_to_container():
                    try:
                        while True:
                            msg = await websocket.receive()
                            if msg["type"] == "websocket.receive":
                                # Read-only "View As": drain browser frames but
                                # never inject input into the student's session.
                                if ws_imp:
                                    continue
                                if "bytes" in msg and msg["bytes"]:
                                    await upstream.send_bytes(msg["bytes"])
                                elif "text" in msg and msg["text"]:
                                    await upstream.send_str(msg["text"])
                            elif msg["type"] == "websocket.disconnect":
                                break
                    except WebSocketDisconnect:
                        pass
                    except Exception as e:
                        logger.debug(f"standalone browser→container relay ended: {e}")
                    finally:
                        await upstream.close()

                async def container_to_browser():
                    try:
                        async for msg in upstream:
                            if msg.type == aiohttp.WSMsgType.BINARY:
                                await websocket.send_bytes(msg.data)
                            elif msg.type == aiohttp.WSMsgType.TEXT:
                                await websocket.send_text(msg.data)
                            elif msg.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSING, aiohttp.WSMsgType.CLOSED):
                                break
                            elif msg.type == aiohttp.WSMsgType.ERROR:
                                break
                    except Exception as e:
                        logger.debug(f"standalone container→browser relay ended: {e}")
                    finally:
                        try:
                            await websocket.close()
                        except Exception:
                            pass

                done, pending = await asyncio.wait(
                    [
                        asyncio.create_task(browser_to_container()),
                        asyncio.create_task(container_to_browser()),
                    ],
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in pending:
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass

    except aiohttp.ClientError as e:
        logger.warning(f"Failed to connect to standalone RangeBox websockify at {rangebox_ws_url}: {e}")
        try:
            await websocket.close(code=4502, reason="RangeBox not ready")
        except Exception:
            pass
    except Exception as e:
        logger.warning(f"Standalone RangeBox VNC proxy error: {e}")
        try:
            await websocket.close(code=4500, reason="Proxy error")
        except Exception:
            pass




























# ─── Session-based REST endpoints ──────────────────────────────────

def _subnet_base(network_subnet: str | None) -> str | None:
    if not network_subnet:
        return None
    try:
        return ".".join(network_subnet.split("/")[0].split(".")[:3])
    except (AttributeError, IndexError):
        return None


def _json_list(raw) -> list:
    if not raw:
        return []
    try:
        value = json.loads(raw) if isinstance(raw, str) else raw
        return value if isinstance(value, list) else []
    except (TypeError, ValueError):
        return []


def _rangebox_lab_context(db: Session, session: LabSession, current_user: User) -> dict:
    """Lab details the RangeBox window needs for the flag and IP dock.

    The exercise page used to be the only place that knew the target IPs and
    the flag form. Passing the same information into the RangeBox page lets a
    learner stay on the desktop while reading the addresses and submitting the
    flag.
    """
    lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Exercise not found")

    reveal_ips = bool(getattr(lab, "show_target_ips", False))
    base = _subnet_base(session.network_subnet) if reveal_ips else None

    target_ips = []
    if base:
        for node in _json_list(lab.topology_nodes):
            try:
                offset = int(node.get("ip_offset"))
            except (TypeError, ValueError, AttributeError):
                continue
            target_ips.append({
                "id": node.get("id", ""),
                "label": node.get("label") or node.get("id") or "Target",
                "type": node.get("type", "server"),
                "ip": f"{base}.{offset}",
            })

    hostnames = []
    for entry in _json_list(lab.hostnames):
        if not isinstance(entry, dict):
            continue
        hostname = entry.get("hostname")
        if not hostname:
            continue
        ip = None
        if base:
            try:
                ip = f"{base}.{int(entry.get('ip_offset'))}"
            except (TypeError, ValueError):
                ip = None
        hostnames.append({
            "hostname": hostname,
            "description": entry.get("description", ""),
            "ip": ip,
        })

    completed = db.query(LabCompletion.id).filter(
        LabCompletion.user_id == current_user.id,
        LabCompletion.lab_id == lab.id,
        LabCompletion.flag_submitted.isnot(None),
        LabCompletion.flag_submitted != "",
    ).first() is not None

    # Prefer the course that assigned this lab, so a correct answer counts for
    # course credit when the RangeBox was opened from a course exercise.
    course_id = None
    enrollment = db.query(CourseEnrollment).join(
        CourseLabAssignment,
        CourseLabAssignment.course_id == CourseEnrollment.course_id,
    ).filter(
        CourseEnrollment.user_id == current_user.id,
        CourseLabAssignment.lab_id == lab.id,
    ).order_by(CourseEnrollment.enrolled_at.desc()).first()
    if enrollment:
        course_id = enrollment.course_id

    return {
        "session_id": session.id,
        "lab_id": lab.id,
        "lab_slug": lab.slug,
        "lab_name": lab.name,
        "network_subnet": session.network_subnet,
        "target_ips": target_ips,
        "hostnames": hostnames,
        "completed": completed,
        "course_id": course_id,
    }


@router.get("/{session_id}/lab")
def rangebox_lab(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return the lab name, target IPs, and flag state for this RangeBox."""
    session = db.query(LabSession).filter(
        LabSession.id == session_id,
        LabSession.user_id == current_user.id,
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return _rangebox_lab_context(db, session, current_user)


@router.get("/{session_id}/status")
def rangebox_status(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get RangeBox container status for an active lab session."""
    session = db.query(LabSession).filter(
        LabSession.id == session_id,
        LabSession.user_id == current_user.id,
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.rangebox_enabled:
        raise HTTPException(status_code=400, detail="RangeBox not enabled for this session")

    lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
    lab_slug = lab.slug if lab else "unknown"

    return docker_manager.get_rangebox_status(current_user.id, lab_slug)


# ─── Session-based WebSocket VNC proxy ─────────────────────────────

@router.websocket("/{session_id}/vnc")
async def rangebox_vnc_proxy(
    websocket: WebSocket,
    session_id: int,
    token: str = Query(default=""),
):
    """
    Bidirectional WebSocket proxy between the browser (noVNC client)
    and the RangeBox container's websockify server.

    Auth: single-use WebSocket ticket passed as ?token= query parameter.
    """
    # ── 1. Authenticate ──────────────────────────────────────────────
    if not token:
        await websocket.close(code=4401, reason="Missing token")
        return

    user_id, ws_imp = _authenticate_ws(token)
    if user_id is None:
        await websocket.close(code=4401, reason="Invalid token")
        return
    if ws_imp:
        await websocket.close(code=4403, reason="Impersonation is read-only")
        return

    # ── 2. Validate session ownership ────────────────────────────────
    db = SessionLocal()
    try:
        session = db.query(LabSession).filter(
            LabSession.id == session_id,
            LabSession.user_id == user_id,
            LabSession.status == "running",
        ).first()

        if not session:
            await websocket.close(code=4404, reason="No active session")
            return

        if not session.rangebox_enabled:
            await websocket.close(code=4400, reason="RangeBox not enabled")
            return

        lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
        lab_slug = lab.slug if lab else "unknown"
    finally:
        db.close()

    # ── 3. Resolve RangeBox container address ──────────────────────────
    rangebox_ip = await run_in_threadpool(
        docker_manager.get_rangebox_ip, user_id, lab_slug
    )
    if not rangebox_ip:
        await websocket.close(code=4500, reason="RangeBox IP not found")
        return

    rangebox_ws_url = f"ws://{rangebox_ip}:{docker_manager.RANGEBOX_NOVNC_PORT}/websockify"

    # ── 4. Connect to the upstream RangeBox websockify ─────────────────
    try:
        import aiohttp
    except ImportError:
        logger.error("aiohttp is required for RangeBox WebSocket proxy. pip install aiohttp")
        await websocket.close(code=4500, reason="Server configuration error")
        return

    await websocket.accept(subprotocol="binary")

    try:
        async with aiohttp.ClientSession() as http_session:
            async with http_session.ws_connect(
                rangebox_ws_url,
                headers={"Origin": f"http://{rangebox_ip}:{docker_manager.RANGEBOX_NOVNC_PORT}"},
                protocols=["binary"],
                max_msg_size=16 * 1024 * 1024,  # 16MB - VNC can send large frames
            ) as upstream:
                # ── 5. Bidirectional relay ────────────────────────────

                async def browser_to_container():
                    """Forward messages from browser → RangeBox."""
                    try:
                        while True:
                            msg = await websocket.receive()
                            if msg["type"] == "websocket.receive":
                                # Read-only "View As": drain browser frames but
                                # never inject input into the student's session.
                                if ws_imp:
                                    continue
                                if "bytes" in msg and msg["bytes"]:
                                    await upstream.send_bytes(msg["bytes"])
                                elif "text" in msg and msg["text"]:
                                    await upstream.send_str(msg["text"])
                            elif msg["type"] == "websocket.disconnect":
                                break
                    except WebSocketDisconnect:
                        pass
                    except Exception as e:
                        logger.debug(f"browser→container relay ended: {e}")
                    finally:
                        await upstream.close()

                async def container_to_browser():
                    """Forward messages from RangeBox → browser."""
                    try:
                        async for msg in upstream:
                            if msg.type == aiohttp.WSMsgType.BINARY:
                                await websocket.send_bytes(msg.data)
                            elif msg.type == aiohttp.WSMsgType.TEXT:
                                await websocket.send_text(msg.data)
                            elif msg.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSING, aiohttp.WSMsgType.CLOSED):
                                break
                            elif msg.type == aiohttp.WSMsgType.ERROR:
                                break
                    except Exception as e:
                        logger.debug(f"container→browser relay ended: {e}")
                    finally:
                        try:
                            await websocket.close()
                        except Exception:
                            pass

                # Run both directions concurrently; when either ends, cancel the other
                done, pending = await asyncio.wait(
                    [
                        asyncio.create_task(browser_to_container()),
                        asyncio.create_task(container_to_browser()),
                    ],
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in pending:
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass

    except aiohttp.ClientError as e:
        logger.warning(f"Failed to connect to RangeBox websockify at {rangebox_ws_url}: {e}")
        try:
            await websocket.close(code=4502, reason="RangeBox not ready")
        except Exception:
            pass
    except Exception as e:
        logger.warning(f"RangeBox VNC proxy error: {e}")
        try:
            await websocket.close(code=4500, reason="Proxy error")
        except Exception:
            pass


# ─── Admin: view a student's RangeBox VNC session ─────────────────

@router.websocket("/admin/{target_user_id}/{session_id}/vnc")
async def admin_rangebox_vnc_proxy(
    websocket: WebSocket,
    target_user_id: int,
    session_id: int,
    token: str = Query(default=""),
):
    """
    Admin-only WebSocket proxy to view a student's RangeBox.
    Authenticates the caller as an admin, then proxies VNC to
    the target student's RangeBox container.
    """
    # ── 1. Authenticate caller ───────────────────────────────────
    if not token:
        await websocket.close(code=4401, reason="Missing token")
        return

    admin_user_id, _ws_imp = _authenticate_ws(token)
    if admin_user_id is None:
        await websocket.close(code=4401, reason="Invalid token")
        return

    # ── 2. Verify caller is an admin ─────────────────────────────
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.id == admin_user_id, User.is_active == True).first()
        if not admin or admin.role != "admin":
            await websocket.close(code=4403, reason="Admin access required")
            return

        # ── 3. Look up the target student's session ──────────────
        session = db.query(LabSession).filter(
            LabSession.id == session_id,
            LabSession.user_id == target_user_id,
            LabSession.status == "running",
        ).first()

        if not session:
            await websocket.close(code=4404, reason="No active session for target user")
            return

        lab = db.query(Lab).filter(Lab.id == session.lab_id).first()
        lab_slug = lab.slug if lab else "unknown"
        has_session_rangebox = bool(session.rangebox_enabled)
    finally:
        db.close()

    # ── 4. Resolve target student's RangeBox IP ──────────────────
    # Try lab-specific RangeBox first, then fall back to standalone. The
    # lab-specific resolver returns None when its proxy network is missing,
    # so a missing session cannot fall through to another lab's address.
    rangebox_ip = None
    if has_session_rangebox:
        lab_rb_status = await run_in_threadpool(
            docker_manager.get_rangebox_status, target_user_id, lab_slug, False
        )
        if lab_rb_status.get("status") == "running":
            rangebox_ip = await run_in_threadpool(
                docker_manager.get_rangebox_ip, target_user_id, lab_slug
            )

    # Fall back to standalone RangeBox (student may be using standalone
    # even if the lab session itself doesn't have rangebox_enabled)
    if not rangebox_ip:
        standalone_status = await run_in_threadpool(
            docker_manager.get_standalone_rangebox_status, target_user_id, False
        )
        if standalone_status.get("status") == "running":
            rangebox_ip = await run_in_threadpool(
                docker_manager.get_standalone_rangebox_ip, target_user_id
            )

    if not rangebox_ip:
        await websocket.close(code=4500, reason="Student RangeBox not found or not running")
        return

    rangebox_ws_url = f"ws://{rangebox_ip}:{docker_manager.RANGEBOX_NOVNC_PORT}/websockify"
    logger.info(f"Admin {admin.username} viewing RangeBox for user {target_user_id} session {session_id}")

    # ── 5. Proxy (same relay logic as regular endpoint) ──────────
    try:
        import aiohttp
    except ImportError:
        await websocket.close(code=4500, reason="Server configuration error")
        return

    await websocket.accept(subprotocol="binary")

    try:
        async with aiohttp.ClientSession() as http_session:
            async with http_session.ws_connect(
                rangebox_ws_url,
                headers={"Origin": f"http://{rangebox_ip}:{docker_manager.RANGEBOX_NOVNC_PORT}"},
                protocols=["binary"],
                max_msg_size=16 * 1024 * 1024,
            ) as upstream:

                async def browser_to_container():
                    try:
                        while True:
                            msg = await websocket.receive()
                            if msg["type"] == "websocket.receive":
                                if "bytes" in msg and msg["bytes"]:
                                    await upstream.send_bytes(msg["bytes"])
                                elif "text" in msg and msg["text"]:
                                    await upstream.send_str(msg["text"])
                            elif msg["type"] == "websocket.disconnect":
                                break
                    except WebSocketDisconnect:
                        pass
                    except Exception as e:
                        logger.debug(f"admin browser→container relay ended: {e}")
                    finally:
                        await upstream.close()

                async def container_to_browser():
                    try:
                        async for msg in upstream:
                            if msg.type == aiohttp.WSMsgType.BINARY:
                                await websocket.send_bytes(msg.data)
                            elif msg.type == aiohttp.WSMsgType.TEXT:
                                await websocket.send_text(msg.data)
                            elif msg.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSING, aiohttp.WSMsgType.CLOSED):
                                break
                            elif msg.type == aiohttp.WSMsgType.ERROR:
                                break
                    except Exception as e:
                        logger.debug(f"admin container→browser relay ended: {e}")
                    finally:
                        try:
                            await websocket.close()
                        except Exception:
                            pass

                done, pending = await asyncio.wait(
                    [
                        asyncio.create_task(browser_to_container()),
                        asyncio.create_task(container_to_browser()),
                    ],
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in pending:
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass

    except Exception as e:
        logger.warning(f"Admin RangeBox VNC proxy error: {e}")
        try:
            await websocket.close(code=4500, reason="Proxy error")
        except Exception:
            pass

