"""The unified question bank and its human review state."""

from __future__ import annotations

import uuid

import pytest

from app.auth import get_password_hash
from app.models import User
from app.services import exercise_quiz, question_bank


def _bank(prompt: str) -> str:
    return f"""
questions:
  - id: "q1"
    prompt: "{prompt}"
    options: ["Correct", "Wrong A", "Wrong B", "Wrong C"]
    correct: 0
    explanation: "The first authored option is correct."
  - id: "q2"
    prompt: "Which option is second?"
    options: ["Correct", "Wrong A", "Wrong B", "Wrong C"]
    correct: 0
    explanation: "The first authored option is correct."
"""


@pytest.fixture()
def lab_root(tmp_path, monkeypatch):
    lab_dir = tmp_path / "Track" / "lab-one"
    lab_dir.mkdir(parents=True)
    (lab_dir / "lab.yaml").write_text("name: Lab One\n", encoding="utf-8")
    (lab_dir / "quiz.yaml").write_text(_bank("What is the control?"), encoding="utf-8")
    monkeypatch.setattr(exercise_quiz, "LABS_ROOT", tmp_path)
    exercise_quiz.reset_cache()
    yield tmp_path
    exercise_quiz.reset_cache()


def _admin(db) -> User:
    suffix = uuid.uuid4().hex[:8]
    user = User(
        username=f"qbank_{suffix}",
        email=f"qbank_{suffix}@example.edu",
        hashed_password=get_password_hash(uuid.uuid4().hex),
        role="admin",
        is_active=True,
        is_approved=True,
        institution_id="default",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.mark.db
def test_all_questions_includes_lab_certification_and_level_sources(db_session, lab_root):
    result = question_bank.all_questions(db_session, "default")

    sources = {row["source"] for row in result["questions"]}
    assert "lab" in sources
    assert "certification" in sources
    lab = next(row for row in result["questions"] if row["source"] == "lab")
    assert lab["prompt"] == "What is the control?"
    assert lab["answer"] == "Correct"
    assert lab["content_hash"]


@pytest.mark.db
def test_review_state_is_recorded_and_filters(db_session, lab_root):
    admin = _admin(db_session)
    question = next(
        row for row in question_bank.all_questions(db_session, "default")["questions"]
        if row["source"] == "lab"
    )

    reviewed = question_bank.record_review(
        db_session, admin, question["key"], "reviewed", "Checked against the objective."
    )
    assert reviewed["review"]["status"] == "reviewed"
    assert reviewed["review"]["reviewed_by"] == admin.username
    assert reviewed["review"]["note"].startswith("Checked")

    reviewed_only = question_bank.all_questions(db_session, "default", status="reviewed")
    assert reviewed_only["questions"]
    assert all(row["review"]["status"] == "reviewed" for row in reviewed_only["questions"])

    flagged = question_bank.record_review(
        db_session, admin, question["key"], "flagged", "Answer needs rewriting."
    )
    assert flagged["review"]["status"] == "flagged"


@pytest.mark.db
def test_editing_a_question_invalidates_its_review(db_session, lab_root):
    admin = _admin(db_session)
    question = next(
        row for row in question_bank.all_questions(db_session, "default")["questions"]
        if row["source"] == "lab"
    )
    question_bank.record_review(db_session, admin, question["key"], "reviewed", "ok")

    (lab_root / "Track" / "lab-one" / "quiz.yaml").write_text(
        _bank("What is the revised control?"), encoding="utf-8"
    )
    exercise_quiz.reset_cache()

    after = next(
        row for row in question_bank.all_questions(db_session, "default")["questions"]
        if row["key"] == question["key"]
    )
    assert after["prompt"] == "What is the revised control?"
    assert after["review"]["status"] == "unreviewed"
    assert after["review"]["changed_since_review"] is True


@pytest.mark.db
def test_a_review_is_rejected_if_the_question_changed_since_it_was_loaded(
    db_session, lab_root
):
    admin = _admin(db_session)
    question = next(
        row for row in question_bank.all_questions(db_session, "default")["questions"]
        if row["source"] == "lab"
    )
    with pytest.raises(ValueError):
        question_bank.record_review(
            db_session,
            admin,
            question["key"],
            "reviewed",
            "",
            expected_hash="not-the-current-hash",
        )


@pytest.mark.db
def test_unknown_question_key_is_rejected(db_session, lab_root):
    admin = _admin(db_session)
    with pytest.raises(KeyError):
        question_bank.record_review(db_session, admin, "lab:missing:q1", "reviewed")


@pytest.mark.db
def test_a_malformed_bank_is_reported_not_hidden(db_session, lab_root):
    broken = lab_root / "Track" / "lab-broken"
    broken.mkdir()
    (broken / "lab.yaml").write_text("name: Broken\n", encoding="utf-8")
    (broken / "quiz.yaml").write_text(
        """
questions:
  - id: "q1"
    prompt: "Only one question"
    options: ["A", "B"]
    correct: 0
    explanation: "A quiz needs two questions."
""",
        encoding="utf-8",
    )
    exercise_quiz.reset_cache()

    result = question_bank.all_questions(db_session, "default")

    assert any("lab-broken" in error for error in result["errors"])

