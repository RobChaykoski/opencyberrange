"""Course staff candidates (5.63.4).

The per-course staff role is what makes someone a mentor, TA, or co-instructor;
their account role is usually student. The candidate list must therefore offer
institution members, not just accounts whose global role already matches.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timedelta

from app.auth import get_password_hash
from app.models import Course, User
from app.routers.courses import list_course_staff_candidates


def _user(db, role="student") -> User:
    suffix = uuid.uuid4().hex[:8]
    user = User(
        username=f"staff_{suffix}",
        email=f"staff_{suffix}@example.edu",
        hashed_password=get_password_hash(uuid.uuid4().hex),
        is_active=True,
        role=role,
        is_approved=True,
        institution_id="default",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_a_student_can_be_assigned_as_course_staff(db_session):
    instructor = _user(db_session, "instructor")
    learner = _user(db_session, "student")
    suffix = uuid.uuid4().hex[:6]
    course = Course(
        name=f"Staff test {suffix}",
        code=f"ST{suffix}",
        semester="2026F",
        invite_code=f"st-{suffix}",
        instructor_id=instructor.id,
        institution_id="default",
        start_date=datetime.utcnow() - timedelta(days=1),
        end_date=datetime.utcnow() + timedelta(days=30),
        is_active=True,
    )
    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)
    try:
        result = asyncio.run(
            list_course_staff_candidates(course.id, db_session, instructor)
        )
        ids = [row["id"] for row in result["candidates"]]
        assert learner.id in ids
        assert instructor.id not in ids
    finally:
        db_session.query(Course).filter(Course.id == course.id).delete()
        db_session.query(User).filter(User.id.in_([instructor.id, learner.id])).delete(
            synchronize_session=False
        )
        db_session.commit()
