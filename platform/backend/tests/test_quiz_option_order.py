"""Quiz options must not reveal the answer by position.

Banks are authored with the correct option first. The API serves a shuffled
order and grades against the authored index, so a learner who picks the correct
text always passes, regardless of where it is displayed.
"""

from __future__ import annotations

import hashlib
import uuid

import pytest

from app.models import Lab, User
from app.services import exercise_quiz, quiz_order


def test_shuffle_is_a_permutation_and_varies_with_the_seed():
    options = ["A", "B", "C", "D"]
    first, first_order = quiz_order.shuffled(options, "seed", 1)
    second, second_order = quiz_order.shuffled(options, "seed", 2)

    assert sorted(first) == options
    assert sorted(first_order) == [0, 1, 2, 3]
    assert first_order != second_order


def test_a_displayed_choice_maps_back_to_the_authored_index():
    options = ["correct", "wrong-1", "wrong-2", "wrong-3"]
    displayed, indices = quiz_order.shuffled(options, "seed", 7)
    picked = displayed.index("correct")

    assert quiz_order.authored_index(picked, indices) == 0
    assert quiz_order.displayed_index(0, indices) == picked


@pytest.mark.db
def test_exercise_quiz_accepts_the_displayed_correct_option(
    db_session, test_user, tmp_path, monkeypatch
):
    lab_dir = tmp_path / "Track" / "lab-one"
    lab_dir.mkdir(parents=True)
    (lab_dir / "lab.yaml").write_text("name: Lab One\n", encoding="utf-8")
    questions = []
    for index in range(3):
        questions.append(
            f"""
  - id: "q{index}"
    prompt: "Question {index}?"
    options: ["Correct {index}", "Wrong {index} A", "Wrong {index} B", "Wrong {index} C"]
    correct: 0
    explanation: "The first authored option is correct."
"""
        )
    (lab_dir / "quiz.yaml").write_text(
        "questions:\n" + "".join(questions), encoding="utf-8"
    )
    monkeypatch.setattr(exercise_quiz, "LABS_ROOT", tmp_path)
    exercise_quiz.reset_cache()

    suffix = uuid.uuid4().hex[:8]
    lab = Lab(
        name=f"Quiz order {suffix}",
        slug="lab-one",
        description="Quiz option order",
        compose_file="services: {}\n",
        is_active=True,
        visibility="public",
        flag_hash=hashlib.sha256(b"OCR{quiz_order}").hexdigest(),
    )
    db_session.add(lab)
    db_session.commit()
    db_session.refresh(lab)

    started = exercise_quiz.start_attempt(db_session, test_user, lab)
    answers = {}
    positions = []
    for question in started["questions"]:
        correct_text = next(
            option for option in question["options"] if option.startswith("Correct")
        )
        positions.append(question["options"].index(correct_text))
        answers[question["id"]] = question["options"].index(correct_text)

    # The correct text is not pinned to the first position for every question.
    assert any(position != 0 for position in positions)

    result = exercise_quiz.submit_attempt(
        db_session, test_user, lab, started["attempt_id"], answers
    )

    assert result["score"] == 100
    assert all(item["correct"] for item in result["results"])
    for item in result["results"]:
        assert item["options"][item["correct_index"]].startswith("Correct")

    db_session.query(Lab).filter(Lab.id == lab.id).delete()
    db_session.commit()
    exercise_quiz.reset_cache()
