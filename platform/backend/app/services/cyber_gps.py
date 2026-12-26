"""Cybersecurity GPS: optional direction finding from evidence and interest.

The GPS answers "where am I, where could I go, and what should I try next?"
It uses the learner's competency assessment, recent growth, and optional answers.
Answers are used only for the current view and are not stored.
"""

from __future__ import annotations

from pathlib import Path

import yaml
from sqlalchemy.orm import Session

from app.models import User
from app.services.competency_assessment import build_competency_assessment_profile
from app.services.learning_opportunities import credentials_for_role, credentials_for_user
from app.services.role_readiness import build_role_readiness, load_roles

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
GPS_FILE = DATA_DIR / "cyber-gps.yaml"

# Published fit weights. They are returned in the payload and stored with a
# report snapshot so a later tuning change cannot rewrite an old report.
FIT_WEIGHTS = {
    "without_interest": {"evidence": 0.75, "growth": 0.25},
    "with_interest": {"evidence": 0.55, "interest": 0.25, "growth": 0.20},
    "interest_max_scale": 100,
    "growth_scale": 25,
    "external_credential_boost": {"per_credential": 5.0, "max": 10.0},
}


def external_fit_boost(matched_credentials: int) -> float:
    """Bounded self-reported-credential boost for one direction."""
    spec = FIT_WEIGHTS["external_credential_boost"]
    return round(min(float(spec["max"]), float(spec["per_credential"]) * max(0, matched_credentials)), 1)

_gps_cache: dict | None = None


def load_gps() -> dict:
    global _gps_cache
    if _gps_cache is None:
        with GPS_FILE.open("r", encoding="utf-8") as handle:
            _gps_cache = yaml.safe_load(handle) or {}
    return _gps_cache


def _questions_public() -> list[dict]:
    return [
        {
            "id": question["id"],
            "prompt": question["prompt"],
            "help": question.get("help"),
            "optional": True,
            "options": [
                {"id": option["id"], "label": option["label"]}
                for option in question.get("options", [])
            ],
        }
        for question in load_gps().get("questions", [])
    ]


def _valid_answers(answers: dict | None) -> dict[str, str]:
    if not answers:
        return {}
    valid = {}
    for question in load_gps().get("questions", []):
        value = answers.get(question["id"])
        if value and any(option["id"] == value for option in question.get("options", [])):
            valid[question["id"]] = value
    return valid


def _interest_scores(answers: dict[str, str]) -> dict[str, float]:
    scores: dict[str, float] = {}
    for question in load_gps().get("questions", []):
        selected = answers.get(question["id"])
        if not selected:
            continue
        option = next(
            (item for item in question.get("options", []) if item["id"] == selected),
            None,
        )
        if option is None:
            continue
        for role_id, weight in (option.get("weights") or {}).items():
            scores[role_id] = scores.get(role_id, 0.0) + float(weight)
    return scores


def _flatten(profile: dict) -> dict[str, dict]:
    rows = {}
    for domain in profile.get("domains", []):
        for category in domain.get("categories", []):
            for competency in category.get("competencies", []):
                rows[competency["id"]] = competency
    return rows


def _fit_label(score: float) -> tuple[str, str]:
    if score >= 75:
        return "Strong fit", "green"
    if score >= 50:
        return "Worth exploring", "amber"
    return "Stretch direction", "red"


def _competency_highlights(competency_by_id: dict) -> tuple[list[dict], list[dict]]:
    """Return the strongest measured competencies and the clearest growth areas."""
    measured = sorted(
        [
            {
                "id": competency["id"],
                "name": competency["name"],
                "domain": competency["domain_label"],
                "score": (competency.get("assessment") or {}).get("score"),
                "level": (competency.get("assessment") or {}).get("level", {}).get("label"),
            }
            for competency in competency_by_id.values()
            if (competency.get("assessment") or {}).get("score") is not None
        ],
        key=lambda row: (-(row["score"] or 0), row["name"]),
    )
    strongest = measured[:5]
    strongest_ids = {row["id"] for row in measured[:3]}
    growth = sorted(
        [row for row in measured if row["id"] not in strongest_ids],
        key=lambda row: ((row["score"] or 0), row["name"]),
    )[:3]
    return strongest, growth


def build_gps(
    db: Session,
    user: User,
    answers: dict | None = None,
    summary: dict | None = None,
) -> dict:
    answers = _valid_answers(answers)
    assessment = build_competency_assessment_profile(db, user)
    competency_by_id = _flatten(assessment)
    external_credentials = credentials_for_user(db, user.id)
    roles = load_roles().get("pathways", [])
    role_ids = [
        role["id"]
        for role in roles
        if role.get("flagship")
        or role["id"]
        in {
            "penetration-tester",
            "dfir-analyst",
            "cloud-security-analyst",
            "ai-security-analyst",
        }
    ]
    interest = _interest_scores(answers)
    interest_max = max(interest.values(), default=0.0)

    directions = []
    for role_id in role_ids:
        readiness = build_role_readiness(
            db,
            user,
            role_id,
            summary=summary,
            assessment=assessment,
        )
        role = readiness["role"]
        critical_ids = [
            competency_id
            for competency_id in next(
                (
                    item.get("critical_competencies", [])
                    for item in roles
                    if item["id"] == role_id
                ),
                [],
            )
            if competency_id in competency_by_id
        ]
        recent = sum(
            int(competency_by_id[competency_id].get("recent_count") or 0)
            for competency_id in critical_ids
        )
        growth = (
            min(
                100.0,
                (recent / max(1, len(critical_ids)))
                * FIT_WEIGHTS["growth_scale"],
            )
            if critical_ids
            else 0.0
        )
        evidence = float(readiness["readiness"]["score"] or 0)
        role_interest = (
            interest.get(role_id, 0.0)
            / interest_max
            * FIT_WEIGHTS["interest_max_scale"]
            if interest_max
            else None
        )
        if role_interest is None:
            fit_weights = FIT_WEIGHTS["without_interest"]
            fit = (
                fit_weights["evidence"] * evidence
                + fit_weights["growth"] * growth
            )
        else:
            fit_weights = FIT_WEIGHTS["with_interest"]
            fit = (
                fit_weights["evidence"] * evidence
                + fit_weights["interest"] * role_interest
                + fit_weights["growth"] * growth
            )
        matched_credentials = credentials_for_role(external_credentials, role)
        credential_boost = external_fit_boost(len(matched_credentials))
        fit = round(min(100.0, fit + credential_boost), 1)
        label, colour = _fit_label(fit)
        top_domains = readiness["domains"][:2]
        why = [
            f"{domain['label']} evidence is {domain['score']}% of the pathway target."
            for domain in top_domains
        ]
        if role_interest is not None and role_interest > 0:
            why.append("Your answers point toward this kind of work.")
        if growth > 0:
            why.append(f"You have {recent} recent completion(s) in this pathway.")
        if matched_credentials:
            why.append(
                f"{len(matched_credentials)} self-reported external credential(s) map to this pathway "
                f"(+{credential_boost:g} fit planning boost)."
            )
        next_lab = (readiness.get("next_workbooks") or [None])[0]
        next_experiment = (
            f"Try {next_lab['name']}."
            if next_lab
            else f"Review the {readiness['capstone'].get('title') or 'capstone'} brief."
        )
        directions.append(
            {
                "role_id": role_id,
                "title": role["title"],
                "family": role.get("family"),
                "flagship": role.get("flagship"),
                "fit_score": fit,
                "fit_label": label,
                "colour": colour,
                "evidence_score": evidence,
                "interest_score": round(role_interest, 1) if role_interest is not None else None,
                "growth_score": round(growth, 1),
                "external_boost": credential_boost,
                "external_credentials": matched_credentials,
                "why": why,
                "next_experiment": next_experiment,
                "readiness_rating": readiness["readiness"]["rating"]["label"],
            }
        )

    directions.sort(key=lambda row: (-row["fit_score"], row["title"]))

    domains = assessment.get("domains", [])
    top_domains = sorted(
        [
            {
                "key": domain["id"],
                "label": domain["label"],
                "score": round(
                    sum(
                        (competency.get("assessment") or {}).get("score") or 0
                        for category in domain["categories"]
                        for competency in category["competencies"]
                    )
                    / max(
                        1,
                        sum(
                            1
                            for category in domain["categories"]
                            for competency in category["competencies"]
                            if (competency.get("assessment") or {}).get("score") is not None
                        ),
                    ),
                    1,
                ),
                "evidence_count": domain["evidence_count"],
                "recent_count": sum(
                    int(competency.get("recent_count") or 0)
                    for category in domain["categories"]
                    for competency in category["competencies"]
                ),
                "colour": "green"
                if domain["evidence_count"] >= 8
                else "amber"
                if domain["evidence_count"] >= 3
                else "red"
                if domain["evidence_count"] > 0
                else "grey",
            }
            for domain in domains
        ],
        key=lambda row: (-row["score"], -row["evidence_count"]),
    )[:4]

    strongest, growth_competencies = _competency_highlights(competency_by_id)

    time_choice = answers.get("time")
    pace = load_gps().get("pace", {}).get(time_choice) if time_choice else None
    top = directions[0] if directions else None

    return {
        "version": load_gps().get("version"),
        "factor_weights": FIT_WEIGHTS,
        "answers_received": bool(answers),
        "answers_note": (
            "Answers are used for this view only and are not saved. Skip any "
            "question; the evidence-only view still works."
        ),
        "questions": _questions_public(),
        "where_you_are": {
            "top_domains": top_domains,
            "strongest_competencies": strongest,
            "growth_competencies": growth_competencies,
            "competencies_with_evidence": assessment["summary"].get(
                "competencies_with_evidence", 0
            ),
            "evidence_total": sum(
                int(competency.get("evidence_count") or 0)
                for competency in competency_by_id.values()
            ),
            "recent_total": sum(
                int(competency.get("recent_count") or 0)
                for competency in competency_by_id.values()
            ),
        },
        "growth": {
            "recent_domains": [
                row for row in top_domains if row["recent_count"] > 0
            ],
            "note": (
                "Recent means a completion in the last 30 days. Growth is a "
                "practice signal, not a prediction."
            ),
        },
        "pace": pace,
        "directions": directions[:4],
        "external_credentials": external_credentials,
        "next_step": top["next_experiment"] if top else "Complete one exercise to start the map.",
        "disclaimer": (
            "The GPS is a direction aid. It combines practice evidence, recent "
            "activity, optional answers, and a small bounded boost from mapped "
            "self-reported external credentials. It is not a grade, a ranking, or a "
            "prediction of employment."
        ),
    }
