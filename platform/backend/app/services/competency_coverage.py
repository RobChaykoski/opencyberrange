"""Read-only competency coverage for the admin quality view.

The source of truth is the generated contract file. This service does not score
learners; it reports whether the curriculum model is ready for Release 6.

It also builds the subject-matter review packets. Review is a human decision:
the packet gives a reviewer the current contract, the taxonomy names, the
evidence weights, and a checklist. It does not mark anything reviewed.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import yaml

from app.services.competency_contract import (
    contract_for_lab,
    load_contracts,
    taxonomy_ids,
    taxonomy_names,
)
from app.services.lab_naming import parse_lab_slug
from app.services.rubrics import load_rubrics

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BANK_FILE = DATA_DIR / "certification-question-banks.yaml"
ROLES_FILE = DATA_DIR / "curriculum-roles.yaml"
BADGE_FILE = DATA_DIR / "badge-competencies.yaml"
PLATFORM_DIR = Path(__file__).resolve().parents[3]
LABS_DIR = PLATFORM_DIR / "labs"
WEIGHT_EPSILON = 0.001


def _bank_pathways() -> list[dict]:
    with BANK_FILE.open(encoding="utf-8") as handle:
        payload = yaml.safe_load(handle) or {}
    return list(payload.get("pathways") or [])


def coverage_summary() -> dict:
    contracts = load_contracts().get("labs") or {}
    tracks: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "reviewed": 0, "pending": 0})
    pending: list[dict] = []

    for slug, contract in sorted(contracts.items()):
        if not isinstance(contract, dict):
            continue
        track = str(contract.get("track") or "Unknown")
        status = str(contract.get("review_status") or "unknown")
        reviewed = status == "reviewed"
        tracks[track]["total"] += 1
        tracks[track]["reviewed" if reviewed else "pending"] += 1
        if not reviewed:
            pending.append(
                {
                    "slug": slug,
                    "track": track,
                    "difficulty": contract.get("difficulty"),
                    "status": status,
                }
            )

    total = len(contracts)
    reviewed = sum(1 for contract in contracts.values() if isinstance(contract, dict) and contract.get("review_status") == "reviewed")
    return {
        "total": total,
        "reviewed": reviewed,
        "pending": total - reviewed,
        "coverage_percent": round((reviewed / total) * 100, 1) if total else 0.0,
        "rubrics": len(load_rubrics()),
        "tracks": [
            {"track": track, **counts}
            for track, counts in sorted(tracks.items(), key=lambda item: (-item[1]["pending"], item[0]))
        ],
        "pending_labs": pending[:25],
    }


def _weight_sum(items: list) -> float:
    total = 0.0
    for item in items or []:
        if isinstance(item, dict):
            total += float(item.get("weight") or 0)
    return total


def _capstone_coverage(known: set[str]) -> tuple[dict, bool]:
    """Map the role-profile capstones (Capstone Builder inputs) to competencies."""
    try:
        payload = yaml.safe_load(ROLES_FILE.read_text(encoding="utf-8")) or {}
    except OSError:
        payload = {}
    pathways = [row for row in (payload.get("pathways") or []) if isinstance(row, dict) and row.get("id")]
    missing: list[str] = []
    unknown: list[str] = []
    mapped = 0
    for pathway in pathways:
        profile_id = str(pathway.get("id"))
        capstone = pathway.get("capstone") or {}
        critical = [str(item) for item in (pathway.get("critical_competencies") or []) if str(item)]
        if not isinstance(capstone, dict) or not str(capstone.get("title") or "").strip() or not critical:
            missing.append(profile_id)
        for competency_id in critical:
            if competency_id not in known:
                unknown.append(f"{profile_id}:{competency_id}")
        if profile_id not in missing and not any(item.startswith(f"{profile_id}:") for item in unknown):
            mapped += 1
    report = {
        "status": "role_profile_capstones",
        "objects": len(pathways),
        "mapped": mapped,
        "missing": missing,
        "unknown_competencies": unknown,
        "rubric": "capstone-brief",
        "note": (
            "Each role profile defines a capstone with critical competencies; "
            "the Capstone Builder plans from those reviewed competency lists."
        ),
    }
    return report, bool(missing or unknown or not pathways)


def _expected_badges(contracts: dict) -> dict[str, dict]:
    expected: dict[str, dict] = {}
    for path in sorted(LABS_DIR.rglob("lab.yaml")):
        slug = path.parent.name
        contract = contracts.get(slug)
        if not isinstance(contract, dict):
            continue
        track, level, _number = parse_lab_slug(slug)
        if not track or level is None:
            continue
        key = f"{track}:{level}"
        entry = expected.setdefault(key, {"labs": set(), "competencies": set()})
        entry["labs"].add(slug)
        for item in contract.get("competency_ids") or []:
            if isinstance(item, dict) and item.get("id"):
                entry["competencies"].add(str(item["id"]))
    return expected


def _badge_coverage(contracts: dict, known: set[str]) -> tuple[dict, bool]:
    """Validate the explicit per-level badge competency list."""
    try:
        payload = yaml.safe_load(BADGE_FILE.read_text(encoding="utf-8")) or {}
    except OSError:
        payload = {}
    badges = payload.get("badges") or {}
    expected = _expected_badges(contracts)
    missing = sorted(set(expected) - set(badges))
    stale = sorted(set(badges) - set(expected))
    mismatched: list[str] = []
    unknown: list[str] = []
    mapped = 0
    for key, entry in sorted(badges.items()):
        if not isinstance(entry, dict):
            mismatched.append(key)
            continue
        labs = {str(item) for item in (entry.get("labs") or [])}
        competencies = {str(item) for item in (entry.get("competencies") or [])}
        for competency_id in competencies:
            if competency_id not in known:
                unknown.append(f"{key}:{competency_id}")
        want = expected.get(key)
        if want is None:
            continue
        if labs != want["labs"] or competencies != want["competencies"]:
            mismatched.append(key)
            continue
        if not any(item.startswith(f"{key}:") for item in unknown):
            mapped += 1
    problems = bool(missing or stale or mismatched or unknown or not expected)
    report = {
        "status": "explicit_competency_lists",
        "individually_mapped": not problems,
        "total": len(expected),
        "mapped": mapped,
        "missing": missing,
        "stale": stale,
        "mismatched": mismatched,
        "unknown_competencies": unknown,
        "source": "platform/backend/app/data/badge-competencies.yaml",
        "note": (
            "Each level badge lists the competencies of the reviewed lab "
            "contracts in its track level. Event badges are defined by their "
            "event experience, not by the curriculum levels."
        ),
    }
    return report, problems


def release6_audit() -> dict:
    """Check every object that must carry a competency mapping for 6.0."""
    contracts = load_contracts().get("labs") or {}
    known = taxonomy_ids()
    lab_slugs = {path.parent.name for path in LABS_DIR.rglob("lab.yaml")}
    quiz_slugs = {path.parent.name for path in LABS_DIR.rglob("quiz.yaml")}

    missing_competencies: list[str] = []
    unknown_competencies: list[str] = []
    bad_weights: list[str] = []
    for slug, contract in sorted(contracts.items()):
        if not isinstance(contract, dict):
            continue
        links = [
            item
            for item in (contract.get("competency_ids") or [])
            if isinstance(item, dict) and item.get("id")
        ]
        ids = [str(item["id"]) for item in links]
        if not ids:
            missing_competencies.append(slug)
        for competency_id in ids:
            if competency_id not in known:
                unknown_competencies.append(f"{slug}:{competency_id}")
        if abs(_weight_sum(links) - 1.0) > WEIGHT_EPSILON:
            bad_weights.append(f"{slug}:competencies={_weight_sum(links):.3f}")
        if abs(_weight_sum(contract.get("evidence") or []) - 1.0) > WEIGHT_EPSILON:
            bad_weights.append(
                f"{slug}:evidence={_weight_sum(contract.get('evidence') or []):.3f}"
            )

    pathways = _bank_pathways()
    quiz_unmapped = [
        str(pathway.get("id"))
        for pathway in pathways
        if not pathway.get("competencies")
    ]
    quiz_unknown: list[str] = []
    for pathway in pathways:
        for competency_id in pathway.get("competencies") or []:
            if str(competency_id) not in known:
                quiz_unknown.append(f"{pathway.get('id')}:{competency_id}")

    labs_without_contract = sorted(lab_slugs - set(contracts))
    quizzes_without_contract = sorted(quiz_slugs - set(contracts))
    reviewed = sum(
        1
        for contract in contracts.values()
        if isinstance(contract, dict) and contract.get("review_status") == "reviewed"
    )
    base_gaps = (
        bool(missing_competencies)
        or bool(unknown_competencies)
        or bool(bad_weights)
        or bool(quiz_unmapped)
        or bool(quiz_unknown)
        or bool(labs_without_contract)
        or bool(quizzes_without_contract)
    )
    capstones, capstone_gaps = _capstone_coverage(known)
    badges, badge_gaps = _badge_coverage(contracts, known)
    gaps = base_gaps or capstone_gaps or badge_gaps
    foundation_ready = (
        not base_gaps
        and len(contracts) > 0
        and reviewed == len(contracts)
        and len(pathways) > 0
        and not quiz_unmapped
    )
    release_6_ready = foundation_ready and not capstone_gaps and not badge_gaps
    return {
        "labs": {
            "total": len(lab_slugs),
            "contracts": len(contracts),
            "reviewed": reviewed,
            "pending_review": len(contracts) - reviewed,
            "missing_contract": labs_without_contract,
            "missing_competencies": missing_competencies,
            "unknown_competencies": unknown_competencies,
            "bad_weights": bad_weights,
        },
        "quiz_pathways": {
            "total": len(pathways),
            "mapped": len(pathways) - len(quiz_unmapped),
            "unmapped": quiz_unmapped,
            "unknown_competencies": quiz_unknown,
        },
        "exercise_quizzes": {
            "total": len(quiz_slugs),
            "with_contract": len(quiz_slugs) - len(quizzes_without_contract),
            "without_contract": quizzes_without_contract,
        },
        "capstones": capstones,
        "badges": badges,
        "structural_gaps": gaps,
        "foundation_ready": foundation_ready,
        "release_6_ready": release_6_ready,
    }


def pending_contracts(track: str | None = None) -> list[dict]:
    contracts = load_contracts().get("labs") or {}
    rows = []
    for slug, contract in sorted(contracts.items()):
        if not isinstance(contract, dict):
            continue
        if contract.get("review_status") == "reviewed":
            continue
        if track and str(contract.get("track") or "").casefold() != track.casefold():
            continue
        rows.append({"slug": slug, **contract})
    rows.sort(key=lambda row: (str(row.get("track")), row["slug"]))
    return rows


def _checklist() -> list[str]:
    return [
        "The competencies match what the exercise actually requires.",
        "The competency weights reflect the relative effort and importance.",
        "The evidence types can be collected by the platform.",
        "The evidence weights sum to 1.0 and include a human-reviewed artifact where needed.",
        "The assessment criteria are observable and not a restatement of the topic.",
        "No prohibited collection is introduced (keystrokes, mouse movement, exhaustive terminal history).",
        "The workbook path resolves to the authored chapter.",
        "Record the decision in `competency-contract-overrides.yaml` with `review_status: reviewed` and `reviewed_at: YYYY-MM-DD`.",
        "Regenerate the review queue and coverage docs.",
    ]


def build_review_packet(slug: str) -> str:
    contract = contract_for_lab(slug)
    if contract is None:
        raise KeyError(f"unknown contract: {slug}")
    names = taxonomy_names()
    lines = [
        f"# Contract review: {slug}",
        "",
        f"- Track: **{contract.get('track') or 'Unknown'}**",
        f"- Difficulty: {contract.get('difficulty') or 'unknown'}",
        f"- Expected duration: {contract.get('expected_duration_minutes') or 'unknown'} minutes",
        f"- Review status: `{contract.get('review_status') or 'unknown'}`",
        f"- Reviewed at: {contract.get('reviewed_at') or 'not reviewed'}",
        f"- Workbook: `{contract.get('workbook') or 'missing'}`",
        f"- Test steps: {contract.get('test_steps') or 0}",
        f"- Flag required: {'yes' if contract.get('flag_required') else 'no'}",
        "",
        "## Current competencies",
        "",
        "| ID | Name | Weight |",
        "|---|---|---:|",
    ]
    for link in contract.get("competency_ids") or []:
        competency_id = str(link.get("id"))
        lines.append(
            f"| `{competency_id}` | {names.get(competency_id, 'UNKNOWN')} | {link.get('weight')} |"
        )
    lines += [
        "",
        "## Evidence",
        "",
        "| Type | Weight | Source | Validation |",
        "|---|---:|---|---|",
    ]
    for evidence in contract.get("evidence") or []:
        lines.append(
            f"| {evidence.get('type')} | {evidence.get('weight')} | "
            f"`{evidence.get('source')}` | {evidence.get('validation')} |"
        )
    lines += ["", "## Assessment criteria", ""]
    for criterion in contract.get("assessment_criteria") or []:
        lines.append(f"- {criterion}")
    reliability = contract.get("assessment_reliability") or {}
    lines += [
        "",
        "## Reliability",
        "",
        f"- Level: {reliability.get('level')}",
        f"- Score: {reliability.get('score')}",
        f"- Determinism: {reliability.get('determinism')}",
        f"- Independent validation: {reliability.get('independent_validation')}",
        f"- Rationale: {reliability.get('rationale') or 'none'}",
        "",
        "## Review checklist",
        "",
    ]
    lines += [f"- [ ] {item}" for item in _checklist()]
    lines += [
        "",
        "Review is a human decision. This packet does not change the contract.",
        "",
    ]
    return "\n".join(lines)
