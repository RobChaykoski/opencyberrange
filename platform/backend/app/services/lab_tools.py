"""Tool requirements for labs that do not declare them in lab.yaml.

``tools:`` in ``lab.yaml`` is covered by the signed ``lab_hash``. A bulk
metadata backfill there would invalidate every competency review on the edited
labs, so the central file lives beside the other signed data files and is
merged at load time. A lab's own ``tools:`` always wins.

The file is data, not assessed content: it says what the desktop must carry,
not how the lab is judged.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "lab-tools.yaml"


@lru_cache(maxsize=1)
def _load() -> dict[str, list[str]]:
    try:
        raw = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}
    if not isinstance(raw, dict):
        return {}
    labs = raw.get("labs") or {}
    if not isinstance(labs, dict):
        return {}
    return {
        str(slug): [str(tool).strip() for tool in (tools or []) if str(tool).strip()]
        for slug, tools in labs.items()
    }


def reset_cache() -> None:
    _load.cache_clear()


def tools_for_slug(slug: str, lab_data: dict | None = None) -> list[str]:
    """Return the declared tools, falling back to the central requirement file."""
    declared = (lab_data or {}).get("tools") or []
    cleaned = [str(tool).strip() for tool in declared if str(tool).strip()]
    if cleaned:
        return cleaned
    return list(_load().get(str(slug), []))
