#!/usr/bin/env python3
"""Prove the analytics dashboards at 200-learner cohort scale.

Run inside the backend container against a **scratch** database whose name
starts with ``ocr_scale`` (the guard refuses anything else):

    docker exec -e DATABASE_URL=postgresql://.../ocr_scale -i ocr-backend \
        python - < scripts/analytics-scale-proof.py --learners 200

The script creates the schema with ``Base.metadata.create_all`` (as the test
suite does), seeds one course with N learners, completions, and sessions, then
times the dashboard coroutines with a real database session. It prints
p50/p95/max per dashboard and exits non-zero when any p95 is at or above the
2-second budget.

The measurement calls the route coroutines directly, so it proves database and
aggregation cost (the part that grows with the cohort) rather than HTTP
framing. The runtime image does not carry an ASGI test client.

This is a proof harness, not a CI gate: CI runners and production hosts have
different hardware. The guard and the explicit scratch-database requirement
keep it away from live data.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import time
import uuid
from datetime import datetime, timedelta, timezone

from app.database import Base, SessionLocal, engine
from app.models import (
    Course,
    CourseEnrollment,
    CourseLabAssignment,
    Lab,
    LabCompletion,
    LabSession,
    Level,
    PlatformSetting,
    Track,
    User,
)
from app.routers.analytics import (
    course_competency,
    course_exercises,
    course_overview,
    course_readiness,
    reports_activity,
    reports_overview,
)


def seed(learners: int) -> tuple[int, int]:
    db = SessionLocal()
    try:
        suffix = uuid.uuid4().hex[:8]
        now = datetime.now(timezone.utc)
        instructor = User(
            username=f"scale_instructor_{suffix}",
            email=f"scale_instructor_{suffix}@example.edu",
            # The instructor is passed to the coroutines directly, so no
            # password is needed and no Argon2 hash slows the seed.
            hashed_password="!",
            is_active=True,
            is_approved=True,
            role="instructor",
        )
        db.add(instructor)
        db.flush()

        track = Track(
            name=f"Scale Track {suffix}", slug=f"scale-{suffix}", is_active=True
        )
        db.add(track)
        db.flush()
        level = Level(track_id=track.id, level_number=1, name="Scale Level")
        db.add(level)
        db.flush()
        lab = Lab(
            name=f"Scale Lab {suffix}",
            slug=f"scale-lab-{suffix}",
            description="Analytics scale proof lab",
            compose_file="services: {}\n",
            is_active=True,
            visibility="public",
            level_id=level.id,
            duration_minutes=60,
            difficulty="medium",
        )
        db.add(lab)
        db.flush()

        course = Course(
            name=f"Scale Course {suffix}",
            code=f"SC{suffix[:5].upper()}",
            semester="Fall",
            invite_code=f"SC-{suffix}",
            instructor_id=instructor.id,
            start_date=now - timedelta(days=20),
            end_date=now + timedelta(days=20),
            is_active=True,
        )
        db.add(course)
        db.flush()
        db.add(CourseLabAssignment(course_id=course.id, lab_id=lab.id))

        setting = db.query(PlatformSetting).filter(
            PlatformSetting.key == "analytics_min_cohort_size"
        ).first()
        if setting is None:
            db.add(
                PlatformSetting(
                    key="analytics_min_cohort_size",
                    value="5",
                    category="security",
                    description="Scale proof threshold",
                    is_secret=False,
                )
            )

        for index in range(learners):
            student = User(
                username=f"scale_student_{suffix}_{index}",
                email=f"scale_student_{suffix}_{index}@example.edu",
                hashed_password="!",
                is_active=True,
                is_approved=True,
                role="student",
            )
            db.add(student)
            db.flush()
            db.add(
                CourseEnrollment(
                    course_id=course.id,
                    user_id=student.id,
                    enrolled_at=now - timedelta(days=2),
                )
            )
            db.add(
                LabSession(
                    user_id=student.id,
                    lab_id=lab.id,
                    status="stopped",
                    started_at=now - timedelta(days=1),
                    expires_at=now + timedelta(hours=1),
                    stopped_at=now - timedelta(days=1) + timedelta(hours=1),
                )
            )
            db.add(
                LabCompletion(
                    user_id=student.id,
                    lab_id=lab.id,
                    flag_submitted="OCR{scale}",
                    completed_at=now - timedelta(days=1) + timedelta(minutes=index),
                    attempts=1,
                    hints_used=0,
                    time_spent_minutes=15,
                )
            )
        db.commit()
        return instructor.id, course.id
    finally:
        db.close()


def percentile(samples: list[float], fraction: float) -> float:
    ordered = sorted(samples)
    index = max(0, math.ceil(fraction * len(ordered)) - 1)
    return ordered[index]


async def measure(db, instructor, course, iterations: int):
    dashboards = [
        ("course_overview", lambda: course_overview(course.id, db, instructor)),
        ("course_exercises", lambda: course_exercises(course.id, db, instructor)),
        ("course_competency", lambda: course_competency(course.id, db, instructor)),
        ("course_readiness", lambda: course_readiness(course.id, db, instructor)),
        ("reports_overview", lambda: reports_overview(db, instructor)),
        ("reports_activity", lambda: reports_activity(None, None, db, instructor)),
    ]

    results = {}
    for name, call in dashboards:
        samples = []
        payload = None
        for run in range(iterations + 1):  # first call is a warm-up
            started = time.perf_counter()
            payload = await call()
            elapsed = time.perf_counter() - started
            if run:
                samples.append(elapsed)
        results[name] = {
            "p50_ms": round(percentile(samples, 0.50) * 1000, 1),
            "p95_ms": round(percentile(samples, 0.95) * 1000, 1),
            "max_ms": round(max(samples) * 1000, 1),
            "samples": len(samples),
            "cohort_state": (payload or {}).get("cohort_state"),
        }
    return results


def run_proof(args, database_name: str) -> int:
    Base.metadata.create_all(bind=engine)
    instructor_id, course_id = seed(args.learners)

    db = SessionLocal()
    try:
        instructor = db.get(User, instructor_id)
        course = db.get(Course, course_id)
        results = asyncio.run(measure(db, instructor, course, args.iterations))
    finally:
        db.close()

    failures = [
        name
        for name, result in results.items()
        if result["p95_ms"] >= args.budget_ms
    ]
    suppressed = [
        name
        for name, result in results.items()
        if result.get("cohort_state") in {"suppressed", "no_evidence"}
    ]

    payload = {
        "learners": args.learners,
        "iterations": args.iterations,
        "budget_ms": args.budget_ms,
        "database": database_name,
        "dashboards": results,
        "failures": failures,
        "suppressed": suppressed,
        "passed": not failures and not suppressed,
    }
    text = json.dumps(payload, indent=2)
    print(text)
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")

    return 0 if payload["passed"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--learners", type=int, default=200)
    parser.add_argument("--iterations", type=int, default=10)
    parser.add_argument("--budget-ms", type=float, default=2000.0)
    parser.add_argument("--json", dest="json_path", help="write the result JSON here")
    args = parser.parse_args()

    database_name = (engine.url.database or "").lower()
    if not database_name.startswith("ocr_scale"):
        print(
            f"refusing to run against database {database_name!r}; "
            "the name must start with 'ocr_scale'"
        )
        return 2

    return run_proof(args, database_name)


if __name__ == "__main__":
    raise SystemExit(main())
