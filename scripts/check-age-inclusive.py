#!/usr/bin/env python3
"""Fail on age-coded language in the beginning pathway.

The beginning pathway is for new learners of any age. School and grade framing
makes adults feel out of place and makes the content look like a children's
course. This gate keeps the pathway neutral in the labs, workbook, curriculum
manifest, and seed data.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = [
    ROOT / "platform" / "labs" / "Beginning Cybersecurity",
    ROOT / "Workbook" / "CH_BC01_RangeBox_Foundations",
    ROOT / "Workbook" / "CH_BC02_Command_Line_Files_Networks",
    ROOT / "Workbook" / "CH_BC03_Defensive_Evidence",
    ROOT / "Workbook" / "CH_BC04_Applied_Challenges",
]
SINGLE_FILES = [
    ROOT / "curriculum-manifest.yaml",
    ROOT / "platform" / "backend" / "app" / "scripts" / "seed_curriculum.py",
]
PATTERNS = [
    (re.compile(r"high[ -]?school", re.I), "high-school framing"),
    (re.compile(r"\bgrade[s]?\s+\d", re.I), "grade number"),
    (re.compile(r"\bteacher", re.I), "teacher"),
    (re.compile(r"\bclassmate", re.I), "classmate"),
    (re.compile(r"\bschool", re.I), "school"),
    (re.compile(r"\btrusted adult", re.I), "trusted adult"),
    (re.compile(r"\bteen", re.I), "teen"),
    (re.compile(r"\bkid", re.I), "kid"),
    (re.compile(r"\byoung", re.I), "young"),
    (re.compile(r"\bguardian", re.I), "guardian"),
    (re.compile(r"\bcounselor", re.I), "counselor"),
    (re.compile(r"\bprincipal", re.I), "principal"),
    (re.compile(r"\bstudent", re.I), "student (use learner)"),
    (re.compile(r"\bclassroom", re.I), "classroom"),
    (re.compile(r"\bclass account", re.I), "class account"),
    (re.compile(r"\bthird period", re.I), "school period"),
    (re.compile(r"chromebook", re.I), "school device brand"),
]
ALLOWED = {
    "parent process",
    "parent directory",
}
EXTENSIONS = {".md", ".yaml", ".yml", ".py"}


def _files():
    for folder in TARGETS:
        if not folder.exists():
            continue
        for path in folder.rglob("*"):
            if path.is_file() and path.suffix.lower() in EXTENSIONS:
                yield path
    for path in SINGLE_FILES:
        if path.exists():
            yield path


def main() -> int:
    findings = []
    for path in _files():
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if any(allowed in line.lower() for allowed in ALLOWED):
                continue
            for pattern, label in PATTERNS:
                if pattern.search(line):
                    findings.append(f"{path.relative_to(ROOT)}:{number}: {label}: {line.strip()}")
                    break
    if findings:
        print("age-coded language in the beginning pathway:")
        for finding in findings:
            print(f"  {finding}")
        return 1
    print("age-inclusive: beginning pathway has no school, grade, or age-coded terms")
    return 0


if __name__ == "__main__":
    sys.exit(main())
