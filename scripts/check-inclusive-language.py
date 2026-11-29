#!/usr/bin/env python3
"""Inclusive-language gate for learner-facing content.

    python scripts/check-inclusive-language.py --summary

Scans lab scenarios, workbooks, achievement/identity data, front-end copy, and
flag values for terms that the Phase 2 inclusivity checklist asks us to avoid.
A hit is only allowed when it names a path and term with a reason, so an
allowance is a reviewed decision rather than a quiet exclusion.

This is the automated half of docs/INCLUSIVITY-SAFETY-AUDIT.md. Scenarios,
character names, screenshots, and AI-written passages still need human review.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROOTS = [
    ROOT / "platform" / "labs",
    ROOT / "platform" / "backend" / "app" / "data",
    ROOT / "platform" / "frontend" / "src",
    ROOT / "Workbook",
]
SUFFIXES = {".yaml", ".yml", ".md", ".vue", ".js", ".json", ".txt", ".html"}

TERMS = [
    "ninja",
    "guru",
    "rockstar",
    "warrior",
    "savage",
    "master race",
    "manpower",
    "chairman",
    "whitelist",
    "blacklist",
    "guys",
    "crazy",
    "lame",
    "dummy",
    "elite",
    "destroyer",
    "conqueror",
    "supreme",
]

# Reviewed allowances: (term, path suffix) -> reason.
ALLOWED = {
    (
        "insane",
        "ot-3-1-ics-pcap-forensics/containers/guide/site/challenges/ot-cyber4ot-pingscan.md",
    ): "difficulty label inside a generated OT guide; rename when the guide is next rebuilt",
    (
        "wizard",
        "platform/frontend/src/views/Admin.vue",
    ): "first-run setup wizard, standard UI term",
    (
        "master",
        "platform/backend/app/data/competency-taxonomy.yaml",
    ): "placeholder for competency taxonomy names, reviewed with the taxonomy",
}


def allowed(term: str, path: Path) -> str | None:
    text = str(path).replace("\\", "/")
    for (allowed_term, suffix), reason in ALLOWED.items():
        if allowed_term == term and text.endswith(suffix):
            return reason
    return None


def scan() -> list[tuple[str, Path, int, str]]:
    findings: list[tuple[str, Path, int, str]] = []
    patterns = {
        term: re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE) for term in TERMS
    }
    for root in ROOTS:
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in SUFFIXES:
                continue
            if {"node_modules", "dist", ".git", "javascripts"} & set(path.parts):
                continue
            if path.name.endswith(".min.js"):
                continue
            try:
                lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
            except OSError:
                continue
            for number, line in enumerate(lines, 1):
                for term, pattern in patterns.items():
                    if pattern.search(line) and allowed(term, path) is None:
                        findings.append((term, path, number, line.strip()[:120]))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()

    findings = scan()
    by_term: dict[str, int] = {}
    for term, _path, _line, _text in findings:
        by_term[term] = by_term.get(term, 0) + 1

    if findings and not args.summary:
        for term, path, number, text in findings:
            print(f"{path}:{number}: {term!r} — {text}")
    for term, count in sorted(by_term.items()):
        print(f"  {term}: {count}")

    print(
        f"inclusive language: {len(findings)} finding(s) across "
        f"{len({item[1] for item in findings})} file(s)"
    )
    if findings:
        print(
            "Fix the wording, or add a reviewed allowance in "
            "scripts/check-inclusive-language.py with a reason.",
            file=sys.stderr,
        )
        return 1
    print("OK: no unallowlisted exclusionary language in learner-facing content")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
