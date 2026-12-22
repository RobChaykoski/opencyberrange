"""Public, unauthenticated runtime configuration.

Only values that are safe for every visitor belong here. The wiki origin is a
public URL the browser needs before login; it contains no secret.
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.ratelimit import create_limiter
from app.services.community_events import get_community_events
from app.services.settings_service import get_setting_fresh

router = APIRouter()
limiter = create_limiter()


@router.get("/config/public")
@limiter.limit("300/minute")
def public_config(request: Request, db: Session = Depends(get_db)):
    """Return runtime values needed by the SPA before authentication."""
    configured_origin = (get_setting_fresh(db, "wiki_origin", "") or "").strip()
    require_approval = (
        get_setting_fresh(db, "require_approval", "true") or "true"
    ).strip().lower() != "false"
    return JSONResponse(
        {
            # Same-origin by default: the wiki is served under /wiki/ on the
            # same host and certificate the SPA already uses. A split origin is
            # used only when an administrator sets one explicitly, because a
            # split needs its own trusted certificate and HSTS makes a
            # certificate error impossible to bypass.
            "wiki_origin": configured_origin,
            "require_approval": require_approval,
        },
        headers={"Cache-Control": "no-store"},
    )


@router.get("/public/community-events")
@limiter.limit("240/minute")
def community_events(request: Request):
    """Return the public SWOCTS Hub calendar, cached by the backend."""
    payload = get_community_events()
    return JSONResponse(
        payload,
        headers={"Cache-Control": "public, max-age=300"},
    )
