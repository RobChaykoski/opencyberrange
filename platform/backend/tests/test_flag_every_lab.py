"""Every lab must accept the flag a learner can actually find.

A learner who follows the workbook to a correct flag must never be refused.
The launcher decides the grading key at spawn: a rotated value when the lab
declares a sound rotation contract, otherwise the static value from lab.yaml.

These tests exercise that decision for all labs and then submit the value the
learner can obtain through the real ``submit-flag`` endpoint. They are the
regression guard for the linux-1-2 class of defect: a seeded hash the workbook
can never produce.

Run with TEST_DATABASE_URL set (CI does).
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone

import pytest
import yaml

from app.models import FlagAttempt, Lab, LabCompletion, LabSession
from app.routers.labs import (
    _flag_render_plan,
    _render_flag_for_plan,
    _session_flag_env,
)
from app.services import flag_rotation

pytestmark = pytest.mark.db


def _labs() -> list[tuple[str, str, object]]:
    rows = []
    for lab_yaml in sorted(flag_rotation.labs_root().rglob("lab.yaml")):
        data = yaml.safe_load(lab_yaml.read_text(encoding="utf-8")) or {}
        flag = str(data.get("flag") or "").strip()
        if not flag_rotation.is_real_flag(flag):
            continue
        rows.append((lab_yaml.parent.name, flag, lab_yaml.parent))
    return rows


LABS = _labs()


def _launcher_seed(slug: str, flag: str, compose_file: str) -> str | None:
    """The value the launcher would seed for a new session, or None."""
    flag_hash = hashlib.sha256(flag.encode()).hexdigest()
    plan = _flag_render_plan(slug)
    if plan:
        return _render_flag_for_plan(plan)
    _env, session_flag = _session_flag_env(compose_file, flag_hash, slug)
    return session_flag


def test_rotation_is_refused_when_the_static_value_is_discoverable():
    """A lab that cannot rotate must fall back to static grading.

    This is the invariant that makes a defect harmless: the platform may lose
    per-session uniqueness, but it must never grade a value the learner cannot
    find.
    """
    errors = []
    for slug, flag, lab_dir in LABS:
        rotation = flag_rotation.inspect(lab_dir)
        seeded = _launcher_seed(slug, flag, _compose_for(lab_dir))
        if not rotation.sound and seeded is not None:
            errors.append(f"{slug}: unsound rotation was seeded ({seeded})")
    assert not errors, "\n".join(errors)


def test_every_lab_accepts_the_flag_a_learner_can_find(
    client, auth_headers, test_user, db_session
):
    """Submit every lab's discoverable flag through the real endpoint."""
    failures = []
    for slug, flag, lab_dir in LABS:
        compose = _compose_for(lab_dir)
        seeded = _launcher_seed(slug, flag, compose)
        grading_key = seeded or flag

        lab = Lab(
            name=f"Verification {slug}",
            slug=slug,
            description="Flag submission verification",
            compose_file=compose,
            is_active=True,
            visibility="public",
            flag_hash=hashlib.sha256(flag.encode()).hexdigest(),
        )
        db_session.add(lab)
        db_session.commit()
        db_session.refresh(lab)

        if seeded:
            now = datetime.now(timezone.utc)
            db_session.add(
                LabSession(
                    user_id=test_user.id,
                    lab_id=lab.id,
                    status="running",
                    started_at=now,
                    expires_at=now + timedelta(hours=2),
                    seeded_flag_hash=hashlib.sha256(seeded.encode()).hexdigest(),
                )
            )
            db_session.commit()

        response = client.post(
            f"/api/exercises/labs/{lab.id}/submit-flag",
            json={"flag": grading_key},
            headers=auth_headers,
        )
        body = response.json() if response.status_code == 200 else {}
        if response.status_code != 200 or not body.get("correct"):
            failures.append(
                f"{slug}: status={response.status_code} "
                f"seeded={'yes' if seeded else 'no'} body={body}"
            )

        # Reset so the next lab is independent. Child rows come first: the
        # endpoint records attempts and a completion on a correct flag.
        db_session.query(FlagAttempt).filter(FlagAttempt.lab_id == lab.id).delete(
            synchronize_session=False
        )
        db_session.query(LabCompletion).filter(LabCompletion.lab_id == lab.id).delete(
            synchronize_session=False
        )
        db_session.query(LabSession).filter(LabSession.lab_id == lab.id).delete(
            synchronize_session=False
        )
        db_session.query(Lab).filter(Lab.id == lab.id).delete(synchronize_session=False)
        db_session.commit()

    assert not failures, "\n".join(failures)


def _compose_for(lab_dir) -> str:
    compose = lab_dir / "docker-compose.yml"
    try:
        return compose.read_text(encoding="utf-8")
    except OSError:
        return ""
