"""Assessment (exam-mode) policy for labs.

The list lives in ``app/data/exam-labs.yaml`` rather than ``lab.yaml`` so
turning a lab into an assessment does not change its content hash and
invalidate a signed contract review.

Exam labs withhold hints and the workbook from learners and require the
evidence notebook. Instructors and administrators still see everything.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EXAM_FILE = DATA_DIR / "exam-labs.yaml"

STAFF_ROLES = {"instructor", "institution_admin", "admin"}


@lru_cache(maxsize=1)
def exam_lab_slugs() -> frozenset[str]:
    if not EXAM_FILE.is_file():
        return frozenset()
    payload = yaml.safe_load(EXAM_FILE.read_text(encoding="utf-8")) or {}
    return frozenset(
        str(slug).strip()
        for slug in (payload.get("exam_labs") or [])
        if str(slug).strip()
    )


def is_exam_lab(slug: str | None) -> bool:
    return bool(slug) and str(slug) in exam_lab_slugs()


def materials_hidden_for(role: str | None, slug: str | None) -> bool:
    """Whether hints and the workbook are withheld for this caller."""
    return is_exam_lab(slug) and str(role or "") not in STAFF_ROLES
