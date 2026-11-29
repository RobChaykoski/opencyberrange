"""Preloaded survey templates for onboarding and experience feedback."""

from __future__ import annotations

from app.services import survey_templates


def test_templates_are_valid():
    assert survey_templates.validate() == []


def test_every_template_has_a_title_and_questions():
    rows = survey_templates.templates()
    assert len(rows) >= 5
    for row in rows:
        payload = survey_templates.payload(row)
        assert payload["id"]
        assert payload["title"]
        assert payload["questions"]
        assert payload["audience"] in {"learner", "instructor"}


def test_choice_questions_offer_two_options():
    for row in survey_templates.templates():
        for question in survey_templates.payload(row)["questions"]:
            assert question["type"] in {"scale", "choice", "text"}
            if question["type"] == "choice":
                assert len(question["options"]) >= 2


def test_quick_pulse_covers_the_retention_question():
    row = survey_templates.template("first-lab-quick")
    assert row is not None
    prompts = [q["prompt"] for q in survey_templates.payload(row)["questions"]]
    assert any("come back" in prompt.lower() for prompt in prompts)
    assert any("how long" in prompt.lower() for prompt in prompts)


def test_full_assessment_keeps_the_first_15_minutes_sections():
    row = survey_templates.template("first-15-minute-feedback")
    assert row is not None
    prompts = " ".join(
        q["prompt"].lower() for q in survey_templates.payload(row)["questions"]
    )
    for term in ("flag", "commands", "welcome", "confusing", "assistance"):
        assert term in prompts
