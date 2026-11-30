"""Update ``labs.tools`` from lab.yaml plus the central requirement file.

``discover_labs`` performs a full lab sync, which is heavier than a metadata
refresh and does not run on every deploy. This step updates only the tool
column, so a release that adds central requirements reaches the learner UI
without touching the rest of the lab row.

Usage (inside the backend container):
    python -m app.scripts.sync_lab_tools
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import yaml
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Lab
from app.services import lab_tools

LABS_DIR = Path(os.environ.get("LABS_DIR", "/labs"))


def _lab_dirs() -> dict[str, Path]:
    if not LABS_DIR.is_dir():
        return {}
    return {path.parent.name: path.parent for path in LABS_DIR.rglob("lab.yaml")}


def sync(db: Session | None = None) -> int:
    """Update changed rows and return the count. Uses the caller's session."""
    owns_session = db is None
    db = db or SessionLocal()
    try:
        dirs = _lab_dirs()
        updated = 0
        for lab in db.query(Lab).all():
            data = {}
            lab_dir = dirs.get(lab.slug)
            if lab_dir is not None:
                try:
                    data = yaml.safe_load(
                        (lab_dir / "lab.yaml").read_text(encoding="utf-8")
                    ) or {}
                except (OSError, yaml.YAMLError):
                    data = {}
            encoded = json.dumps(lab_tools.tools_for_slug(lab.slug, data))
            if (lab.tools or "[]") != encoded:
                lab.tools = encoded
                updated += 1
        if updated:
            db.commit()
        return updated
    finally:
        if owns_session:
            db.close()


if __name__ == "__main__":
    print(f"updated {sync()} lab(s)")
