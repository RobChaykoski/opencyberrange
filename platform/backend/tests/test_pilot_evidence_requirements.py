"""Soft-gate pilot: the three evidenced labs require the analyst notebook.

The flag still completes the lab, but verified competency needs a submitted
evidence record. These three labs opt in through `analyst_finding_required`, so
the platform's submission requirements must select the notebook and expose the
report questions from their lab.yaml.
"""

from __future__ import annotations

from app.routers.lab_submissions import _lab_requirements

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
