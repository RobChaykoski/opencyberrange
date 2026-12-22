"""Regression guard for course scoreboard privacy (5.65.83).

The legacy course scoreboard exposes peer usernames, student IDs, scores, and
achievements. It is a course-staff view only, and the learner dashboard no
longer exposes a peer rank.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException

from app.auth import get_password_hash
from app.models import Course, CourseEnrollment, CourseStaff, User
from app.routers.courses import get_scoreboard, list_achievements
from app.routers.dashboard import student_dashboard

NOW = datetime.now(timezone.utc).replace(tzinfo=None)


def _user(db, role, suffix):
    user = User(
        username=f"sb_{role}_{suffix}",
        email=f"sb_{role}_{suffix}@example.edu",
        hashed_password=get_password_hash("Correct#Horse7Battery"),
        is_active=True,
        is_approved=True,
        is_admin=role == "admin",
        role=role,
        institution_id="default",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def scoreboard_course(db_session):
    suffix = uuid.uuid4().hex[:8]
    owner = _user(db_session, "instructor", f"{suffix}owner")
    outsider = _user(db_session, "instructor", f"{suffix}out")
    admin = _user(db_session, "admin", f"{suffix}admin")
    inst_admin = _user(db_session, "institution_admin", f"{suffix}inst")
    learner = _user(db_session, "student", f"{suffix}learner")
    assigned_staff = _user(db_session, "student", f"{suffix}staff")

    course = Course(
        name=f"Scoreboard privacy {suffix}",
        code=f"SB{suffix[:5].upper()}",
        semester="2026F",
        invite_code=f"sb-{suffix}",
        instructor_id=owner.id,
        institution_id="default",
        start_date=NOW - timedelta(days=1),
        end_date=NOW + timedelta(days=30),
        is_active=True,
    )
    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    db_session.add_all([
        CourseEnrollment(
            course_id=course.id,
            user_id=learner.id,
            institution_id="default",
        ),
        CourseStaff(
            course_id=course.id,
            user_id=assigned_staff.id,
            staff_role="teaching_assistant",
            institution_id="default",
        ),
    ])
    db_session.commit()

    return {
        "course": course,
        "owner": owner,
        "outsider": outsider,
        "admin": admin,
        "inst_admin": inst_admin,
        "learner": learner,
        "assigned_staff": assigned_staff,
    }


def test_enrolled_learner_cannot_read_peer_scoreboard(db_session, scoreboard_course):
    with pytest.raises(HTTPException) as exc:
        get_scoreboard(
            scoreboard_course["course"].id,
            db_session,
            scoreboard_course["learner"],
        )
    assert exc.value.status_code == 403


def test_unassigned_instructor_cannot_read_scoreboard(db_session, scoreboard_course):
    with pytest.raises(HTTPException) as exc:
        get_scoreboard(
            scoreboard_course["course"].id,
            db_session,
            scoreboard_course["outsider"],
        )
    assert exc.value.status_code == 403


@pytest.mark.parametrize("role", ["owner", "admin", "inst_admin", "assigned_staff"])
def test_course_staff_roles_can_read_scoreboard(db_session, scoreboard_course, role):
    result = get_scoreboard(
        scoreboard_course["course"].id,
        db_session,
        scoreboard_course[role],
    )
    assert result["course"]["id"] == scoreboard_course["course"].id
    assert any(
        entry["user_id"] == scoreboard_course["learner"].id
        for entry in result["scoreboard"]
    )


def test_student_dashboard_does_not_expose_peer_rank(db_session, scoreboard_course):
    result = student_dashboard(db_session, scoreboard_course["learner"])
    assert result["scoreboard_rank"] is None
    assert result["course_name"] is None


def test_enrolled_learner_cannot_list_peer_achievements(db_session, scoreboard_course):
    with pytest.raises(HTTPException) as exc:
        list_achievements(
            scoreboard_course["course"].id,
            db_session,
            scoreboard_course["learner"],
        )
    assert exc.value.status_code == 403


@pytest.mark.parametrize("role", ["owner", "admin", "inst_admin", "assigned_staff"])
def test_course_staff_roles_can_list_achievements(db_session, scoreboard_course, role):
    result = list_achievements(
        scoreboard_course["course"].id,
        db_session,
        scoreboard_course[role],
    )
    assert "achievements" in result
    assert "custom_achievements" in result
