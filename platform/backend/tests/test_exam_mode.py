"""Exam-mode policy: the list is valid and the visibility rules hold."""

from __future__ import annotations

from pathlib import Path

from app.routers.lab_submissions import _lab_requirements
from app.services.exam_mode import (
    exam_lab_slugs,
    is_exam_lab,
    materials_hidden_for,
)

REPO = Path(__file__).resolve().parents[3]
LABS = REPO / "platform" / "labs"


def test_every_exam_slug_exists_in_the_lab_tree():
    slugs = {path.parent.name for path in LABS.rglob("lab.yaml")}
    unknown = sorted(exam_lab_slugs() - slugs)
    assert unknown == []


def test_the_confirmed_assessments_are_exams():
    expected = {
        "linux-midterm-2-full-penetration-test",
        "linux-midterm-3-blind-penetration-test",
        "linux-final-1-branch-office-practice",
        "linux-final-2-clinic-final",
        "linux-final-3-architecture-mock",
        "linux-5-5-capstone-ctf",
        "linux-5-7-black-box-ctf",
        "linux-9-1-meridian-data-breach-assessment",
        "windows-10-1-network-enumeration-assessment",
        "windows-10-2-midterm-assessment",
        "windows-11-9-ad-capstone",
    }
    assert expected == exam_lab_slugs()


def test_learners_lose_materials_but_staff_keep_them():
    slug = "linux-5-5-capstone-ctf"
    assert is_exam_lab(slug)
    assert materials_hidden_for("student", slug)
    for role in ("instructor", "institution_admin", "admin"):
        assert not materials_hidden_for(role, slug)
    assert not materials_hidden_for("student", "linux-1-1-ssh-service-detection")


def test_exam_requires_the_analyst_notebook():
    notebook_required, sections, _questions = _lab_requirements(
        "linux-5-5-capstone-ctf"
    )
    assert notebook_required is True
    assert "notebook" in sections
