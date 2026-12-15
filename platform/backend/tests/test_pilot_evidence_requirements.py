"""Soft-gate pilot: the three evidenced labs require the analyst notebook.

The flag still completes the lab, but verified competency needs a submitted
evidence record. These three labs opt in through `analyst_finding_required`, so
the platform's submission requirements must select the notebook and expose the
report questions from their lab.yaml.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from app.routers.lab_submissions import _lab_requirements

LABS_DIR = Path(__file__).resolve().parents[2] / "labs"

PILOT_LABS = (
    "beginning-cybersecurity-2-5-rangebox-log-review",
    "beginning-cybersecurity-3-1-rangebox-log-detective",
    "software-security-3-4-negative-tests-and-evidence",
)


def test_pilot_labs_require_the_evidence_notebook():
    for slug in PILOT_LABS:
        _lab_requirements.cache_clear()
        notebook_required, sections, questions = _lab_requirements(slug)
        assert notebook_required is True, slug
        assert "notebook" in sections, slug
        assert questions, f"{slug} has no report_questions; the notebook would have no prompts"


def test_pilot_requirements_do_not_ask_for_unmapped_sections():
    for slug in PILOT_LABS:
        _lab_requirements.cache_clear()
        _, sections, _ = _lab_requirements(slug)
        # Only sections the submission model can store may be required.
        assert set(sections) <= {"notebook", "timeline", "detection_text", "attack_mapping"}


def _notebook_opt_in_labs():
    for path in sorted(LABS_DIR.rglob("lab.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if data.get("analyst_finding_required"):
            yield path.parent.name, data


def test_rollout_is_broader_than_the_three_pilot_labs():
    assert len(list(_notebook_opt_in_labs())) >= 44


def test_every_opt_in_lab_requires_the_notebook_and_has_a_non_flag_rubric():
    for slug, data in _notebook_opt_in_labs():
        assert data.get("report_questions"), f"{slug} has no report_questions"
        criteria = [str(c).strip() for c in (data.get("assessment_criteria") or [])]
        non_flag = [
            c
            for c in criteria
            if c.lower() != "submit the correct flag."
            and not c.lower().startswith("pass every automated test step")
        ]
        assert non_flag, f"{slug} sets analyst_finding_required without a non-flag rubric row"
        _lab_requirements.cache_clear()
        notebook_required, sections, questions = _lab_requirements(slug)
        assert notebook_required is True, slug
        assert "notebook" in sections, slug
        assert set(sections) <= {"notebook", "timeline", "detection_text", "attack_mapping"}, slug
        assert questions, slug
