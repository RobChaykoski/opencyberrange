"""Local clean room and external sharing (Release 6.6)."""

from __future__ import annotations

import json
import os
import stat
import uuid
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import app.main as main_module
from app.auth import get_password_hash
from app.models import (
    Course,
    EvidenceRecord,
    ResearchApproval,
    ResearchRequest,
    User,
)
from app.services import cleanroom


def _course(db, instructor) -> Course:
    suffix = uuid.uuid4().hex[:6]
    course = Course(
        name=f"Cleanroom {suffix}",
        code=f"CR{suffix}",
        semester="2026F",
        invite_code=f"cr-{suffix}",
        instructor_id=instructor.id,
        institution_id="default",
        start_date=datetime.utcnow() - timedelta(days=1),
        end_date=datetime.utcnow() + timedelta(days=30),
        is_active=True,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


def _request(db, course, fields, excluded=None) -> ResearchRequest:
    row = ResearchRequest(
        institution_id="default",
        title="Pilot study",
        investigator_name="Dr Test",
        purpose="Evaluate assessment quality",
        ethics_reference="REB-1",
        courses_json=json.dumps([course.id]),
        data_fields_json=json.dumps(fields),
        excluded_fields_json=json.dumps(excluded or []),
        retention_months=12,
        access_model="clean_room",
        status="approved",
        created_by_id=course.instructor_id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def _approve(db, request, course, *, institution=True, learner_id=None):
    if institution:
        db.add(
            ResearchApproval(
                institution_id="default",
                request_id=request.id,
                course_id=course.id,
                actor_type="institution",
                actor_id=course.instructor_id,
                decision="approved",
            )
        )
    if learner_id is not None:
        db.add(
            ResearchApproval(
                institution_id="default",
                request_id=request.id,
                course_id=course.id,
                actor_type="learner",
                actor_id=learner_id,
                decision="approved",
            )
        )
    db.commit()


def _evidence(db, user, course) -> EvidenceRecord:
    row = EvidenceRecord(
        institution_id="default",
        learner_id=user.id,
        source_type="lab",
        source_id="linux-1-1",
        rubric_id="RUB-1",
        rubric_version="1",
        confidence="high",
        collected_at=datetime.utcnow(),
        provenance="test",
        formula_version="1",
        source_fingerprint=uuid.uuid4().hex,
        status="accepted",
        artifact_sha256="b" * 64,
        content_text="private answer",
        course_id=course.id,
        retention_policy="course",
        data_mode="A",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@pytest.fixture()
def cleanroom_course(db_session, test_user):
    course = _course(db_session, test_user)
    yield course
    db_session.query(EvidenceRecord).filter(
        EvidenceRecord.course_id == course.id
    ).delete()
    db_session.query(ResearchApproval).filter(
        ResearchApproval.course_id == course.id
    ).delete()
    db_session.query(ResearchRequest).filter(
        ResearchRequest.title == "Pilot study"
    ).delete()
    db_session.query(Course).filter(Course.id == course.id).delete()
    db_session.commit()


def test_dataset_copies_only_named_fields_and_reports_the_rest(
    db_session, test_user, cleanroom_course
):
    cleanroom_course_data = _request(
        db_session,
        cleanroom_course,
        ["learner_id", "status", "artifact_sha256", "content_text"],
    )
    _approve(
        db_session,
        cleanroom_course_data,
        cleanroom_course,
        learner_id=test_user.id,
    )
    _evidence(db_session, test_user, cleanroom_course)

    dataset = cleanroom.build_dataset(db_session, cleanroom_course_data)
    assert dataset["fields"] == ["learner_id", "status", "artifact_sha256"]
    assert dataset["unavailable_fields"] == ["content_text"]
    assert dataset["records"][0]["artifact_sha256"] == "b" * 64
    assert "content_text" not in dataset["records"][0]


def test_unapproved_learner_rows_are_excluded_and_counted(
    db_session, test_user, cleanroom_course
):
    request = _request(db_session, cleanroom_course, ["learner_id"])
    _approve(db_session, request, cleanroom_course, learner_id=None)
    _evidence(db_session, test_user, cleanroom_course)

    dataset = cleanroom.build_dataset(db_session, request)
    assert dataset["records"] == []
    assert dataset["excluded_learners"] == 1


def test_local_session_writes_a_private_file_and_close_removes_it(
    db_session, test_user, cleanroom_course, tmp_path, monkeypatch
):
    from app.config import settings

    monkeypatch.setattr(settings, "CLEANROOM_ROOT", str(tmp_path))
    request = _request(db_session, cleanroom_course, ["learner_id", "status"])
    _approve(db_session, request, cleanroom_course, learner_id=test_user.id)
    _evidence(db_session, test_user, cleanroom_course)

    session = cleanroom.open_local(db_session, request, test_user.id)
    path = Path(session.dataset_path)
    assert path.is_file()
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert session.record_count == 1

    cleanroom.close(db_session, session)
    assert not path.exists()
    assert session.status == "closed"


def test_sharing_is_refused_until_an_external_enclave_is_configured(
    db_session, test_user, cleanroom_course, tmp_path, monkeypatch
):
    from app.config import settings

    monkeypatch.setattr(settings, "CLEANROOM_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "CLEANROOM_EXTERNAL_URL", "")
    request = _request(db_session, cleanroom_course, ["learner_id"])
    _approve(db_session, request, cleanroom_course, learner_id=test_user.id)
    _evidence(db_session, test_user, cleanroom_course)
    session = cleanroom.open_local(db_session, request, test_user.id)

    with pytest.raises(cleanroom.CleanroomError) as excinfo:
        cleanroom.share_external(db_session, session)
    assert excinfo.value.code == "cleanroom_external_not_configured"


def test_sharing_posts_a_signed_dataset(
    db_session, test_user, cleanroom_course, tmp_path, monkeypatch
):
    from app.config import settings

    monkeypatch.setattr(settings, "CLEANROOM_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "CLEANROOM_EXTERNAL_URL", "https://enclave.test/ingest")
    monkeypatch.setattr(settings, "CLEANROOM_EXTERNAL_SECRET", "s" * 32)

    captured = {}

    class Response:
        status_code = 202
        text = "accepted"

    def fake_post(url, data=None, headers=None, timeout=None):
        captured.update(url=url, data=data, headers=headers)
        return Response()

    import requests

    monkeypatch.setattr(requests, "post", fake_post)

    request = _request(db_session, cleanroom_course, ["learner_id", "status"])
    _approve(db_session, request, cleanroom_course, learner_id=test_user.id)
    _evidence(db_session, test_user, cleanroom_course)
    session = cleanroom.open_local(db_session, request, test_user.id)

    cleanroom.share_external(db_session, session)
    assert captured["url"] == "https://enclave.test/ingest"
    assert "X-OCR-Signature" in captured["headers"]
    assert session.external_receipt == "accepted"

    cleanroom.close(db_session, session)


def test_cleanroom_endpoints_require_authentication(client):
    assert client.get("/api/research/requests/1/cleanroom").status_code == 401
    assert client.post("/api/research/requests/1/cleanroom", json={}).status_code == 401
