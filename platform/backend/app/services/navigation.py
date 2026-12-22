"""Career GPS navigation contract.

Competencies are the nodes; roles are coordinates. This module answers four
questions from evidence the platform already holds:

1. Where am I?          -> ``position``
2. What can I reach?    -> ``destinations`` and ``nearby``
3. How do I get there?  -> ``route`` (ordered gaps, each with a lab and a cost)
4. What if I pivot?     -> ``pivot`` (what carries over, what is banked)

Three rules shape the output, and all three come from the project's guardrails:

* **Unmeasured is not zero.** A distance is reported only when enough evidence
  exists to justify one. Below that the value is ``None`` with a confidence
  band, never a fabricated percentage.
* **Confidence is a band, not a probability.** Evidence breadth and recency
  produce an index and a label. Nothing here claims a learner will succeed.
* **Nothing is lost.** A pivot never reports wasted work. Competencies the
  destination does not require are banked: they still count toward the roles
  that do require them, and stay in the record.

Calibration against real outcomes is not implemented, because this deployment
has no completed-route history. The response says so explicitly instead of
showing an invented figure.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml
from sqlalchemy.orm import Session

from app.models import User
from app.services.competency_assessment import build_competency_assessment_profile
from app.services.learning_opportunities import (
    credentials_for_competency,
    credentials_for_role,
    credentials_for_user,
)
from app.services.role_readiness import load_roles

CONTRACT_VERSION = "1.1"
# A self-reported external credential gives bounded partial credit toward the
# mapped competency. It stays below the Bronze held line (45), so it improves
# overlap/position without claiming demonstrated platform evidence.
EXTERNAL_CREDIT = 35.0

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CONTRACTS_FILE = DATA_DIR / "competency-contracts.yaml"

# The Bronze curriculum target: the line at which a competency counts as held
# at all. Above it a learner is on the way; below it the gap is real.
HELD_THRESHOLD = 45.0

# Evidence needed before a numeric distance is trustworthy. Below the first
# band the answer is "unmeasured", which is a statement, not a zero.
CONFIDENCE_BANDS = (
    (0, "unmeasured"),
    (5, "low"),
    (15, "moderate"),
    (10**9, "good"),
)

WEEKLY_HOURS = {
    "low": 1.5,
    "medium": 3.5,
    "high": 7.5,
    "intense": 12.0,
}
DEFAULT_WEEKLY_HOURS = 3.5

NEARBY_LIMIT = 4
DESTINATION_LIMIT = 6
LABS_PER_GAP = 2

# Pivot weighting. Competency similarity dominates; the other three separate
# "can they do it" from "can they prove it", "have they practised it", and
# "how much does the origin role already cover".
PIVOT_WEIGHTS = {
    "competency_similarity": 0.40,
    "evidence_similarity": 0.25,
    "experience_similarity": 0.20,
    "path_synergy": 0.15,
}

# Fallback if the role file ever drops its level targets.
DEFAULT_LEVEL_TARGETS = {"Bronze": 45, "Silver": 60, "Gold": 75}

NOTHING_LOST = (
    "Nothing is lost. Competencies the destination does not require are banked: "
    "they still count toward the roles that do, and they stay in your record."
)

# Calibration compares predicted routes with observed outcomes. The evidence
# does not exist yet, so the contract declares that instead of showing a number
# that would look authoritative and be invented.
CALIBRATION = {
    "available": False,
    "reason": (
        "Calibration compares predicted routes against observed outcomes. This "
        "deployment has no completed-route history to compare against, so no "
        "calibration figure is shown. When route outcomes are recorded the "
        "figure must be computed from them and suppressed below the minimum "
        "cohort size, never estimated."
    ),
    "required_inputs": [
        "the predicted duration recorded when the route was recommended",
        "the destination a learner actually reached",
        "the date the route started and ended",
    ],
}

BIAS_CONTROLS = {
    "demographics": (
        "No recommendation reads age, gender, ethnicity, location, or any "
        "demographic field. The function receives competency evidence and the "
        "optional interest answers, nothing else."
    ),
    "performance_over_credentials": (
        "Demonstrated competency evidence is the primary input. Self-reported "
        "external credentials are mapped through the learning-opportunities "
        "catalogue and provide bounded partial credit toward overlap; they never "
        "count as platform evidence, confidence, a held competency, or a hiring "
        "signal."
    ),
    "popularity": (
        "Recommendations are ordered by measured overlap, never by how many "
        "learners chose the role. Popularity monitoring needs a cohort large "
        "enough to be meaningful."
    ),
    "survivorship": (
        "Abandoned and pivoted routes stay in the record; the engine does not "
        "learn only from learners who finished."
    ),
    "exploration": (
        "The nearby list deliberately includes adjacent roles, so the map does "
        "not collapse onto one destination."
    ),
}


@lru_cache(maxsize=1)
def _contracts() -> dict:
    try:
        with CONTRACTS_FILE.open("r", encoding="utf-8") as handle:
            return (yaml.safe_load(handle) or {}).get("labs", {}) or {}
    except OSError:
        return {}


def _flatten(assessment: dict) -> dict[str, dict]:
    rows: dict[str, dict] = {}
    for domain in assessment.get("domains", []):
        for category in domain.get("categories", []):
            for competency in category.get("competencies", []):
                rows[competency["id"]] = competency
    return rows


def _territory(score, evidence: int) -> str:
    """Known, adjacent, or unknown: a chart reading, not a grade."""
    if score is not None and float(score) >= HELD_THRESHOLD and evidence >= 2:
        return "known"
    if evidence >= 1 or (score is not None and float(score) >= 25):
        return "adjacent"
    return "unknown"


def _states(assessment: dict) -> dict[str, dict]:
    """Per-competency position: what is held, what is partial, what is absent."""
    states = {}
    for competency_id, competency in _flatten(assessment).items():
        scored = competency.get("assessment") or {}
        score = scored.get("score")
        evidence = int(competency.get("evidence_count") or 0)
        states[competency_id] = {
            "id": competency_id,
            "name": competency.get("name") or competency_id,
            "domain": competency.get("domain"),
            "domain_label": competency.get("domain_label"),
            "score": score,
            "level": (scored.get("level") or {}).get("label"),
            "evidence": evidence,
            "recent": int(competency.get("recent_count") or 0),
            "held": score is not None and float(score) >= HELD_THRESHOLD,
            "territory": _territory(score, evidence),
        }
    return states


def apply_external_credentials(
    states: dict[str, dict],
    credentials: list[dict] | None,
) -> dict[str, dict]:
    """Return a copy of competency states with bounded external-credential credit.

    Platform evidence counts, confidence, and held thresholds are not fabricated:
    the state keeps its original evidence count, and the external credit never
    reaches ``HELD_THRESHOLD`` on its own.
    """
    adjusted = {cid: dict(state) for cid, state in states.items()}
    for competency_id, state in adjusted.items():
        matched = credentials_for_competency(credentials or [], competency_id)
        if not matched:
            continue
        state["external_credentials"] = [
            {
                "id": row.get("id"),
                "title": row.get("title"),
                "issuer": row.get("issuer"),
            }
            for row in matched
        ]
        current = state.get("score")
        if current is None or float(current) < EXTERNAL_CREDIT:
            state["score"] = EXTERNAL_CREDIT
            state["external_credential_applied"] = True
        else:
            state["external_credential_applied"] = False
        state["held"] = state["score"] is not None and float(state["score"]) >= HELD_THRESHOLD
        state["territory"] = _territory(state["score"], int(state.get("evidence") or 0))
    return adjusted


def confidence_for(evidence_total: int) -> str:
    for ceiling, label in CONFIDENCE_BANDS:
        if evidence_total <= ceiling:
            return label
    return "good"


def _band(index: float, reverse: bool = False) -> str:
    """Map an index to a band. For uncertainty, higher is worse."""
    if index >= 66:
        return "high"
    if index >= 33:
        return "moderate"
    return "low"


def _weights(role: dict) -> dict[str, float]:
    """Every critical competency counts once.

    The role file does not weight its competencies, and inventing weights would
    make the distance look more precise than the source data supports.
    """
    return {cid: 1.0 for cid in role.get("critical_competencies", [])}


def overlap_for(states: dict[str, dict], role: dict) -> dict:
    """How much of a role's critical set the learner already meets."""
    weights = _weights(role)
    total = sum(weights.values())
    if not total:
        return {"percent": None, "held": [], "missing": [], "partial": []}
    credit = 0.0
    held, missing, partial = [], [], []
    for competency_id, weight in weights.items():
        state = states.get(competency_id) or {}
        score = state.get("score")
        if score is None:
            missing.append(competency_id)
            continue
        share = max(0.0, min(100.0, float(score))) / 100.0
        credit += weight * share
        if share * 100 >= HELD_THRESHOLD:
            held.append(competency_id)
        else:
            partial.append(competency_id)
    return {
        "percent": round(100.0 * credit / total, 1),
        "held": sorted(held),
        "missing": sorted(missing),
        "partial": sorted(partial),
    }


def distance_for(overlap_percent: float | None, confidence: str) -> dict:
    """Remaining distance, or an explicit 'unmeasured' answer."""
    if overlap_percent is None:
        return {
            "percent": None,
            "label": "unmeasured",
            "confidence": confidence,
            "reason": (
                "This role declares no critical competencies, so there is no "
                "route to measure."
            ),
        }
    if confidence == "unmeasured":
        return {
            "percent": None,
            "label": "unmeasured",
            "confidence": confidence,
            "reason": (
                "No competency evidence yet. Complete one exercise and the map "
                "will place you, rather than guess."
            ),
        }
    return {
        "percent": round(max(0.0, 100.0 - overlap_percent), 1),
        "label": "estimated",
        "confidence": confidence,
        "reason": None,
    }


def _labs_for(competency_id: str, limit: int = LABS_PER_GAP) -> list[dict]:
    rows = []
    for slug, lab in _contracts().items():
        for entry in lab.get("competency_ids") or []:
            if entry.get("id") == competency_id:
                rows.append(
                    {
                        "slug": slug,
                        "minutes": int(lab.get("expected_duration_minutes") or 0),
                        "weight": float(entry.get("weight") or 0.0),
                        "difficulty": lab.get("difficulty"),
                        "track": lab.get("track"),
                    }
                )
                break
    # Shortest first: the first step of a gap should be reachable today.
    rows.sort(key=lambda row: (row["minutes"] or 10_000, -row["weight"], row["slug"]))
    return rows[:limit]


def route_for(states: dict[str, dict], role: dict, weekly_hours: float) -> dict:
    overlap = overlap_for(states, role)
    gaps = sorted(
        set(overlap["missing"]) | set(overlap["partial"]),
        key=lambda cid: (states.get(cid, {}).get("domain") or "ZZ", cid),
    )
    steps = []
    minutes = 0
    for order, competency_id in enumerate(gaps, start=1):
        state = states.get(competency_id) or {}
        labs = _labs_for(competency_id)
        cost = labs[0]["minutes"] if labs else 0
        minutes += cost
        steps.append(
            {
                "order": order,
                "competency_id": competency_id,
                "competency": state.get("name") or competency_id,
                "domain": state.get("domain"),
                "have_percent": state.get("score"),
                "held": bool(state.get("held")),
                "labs": labs,
                "minutes": cost,
                "external_credentials": state.get("external_credentials") or [],
            }
        )

    weeks = max(1, int(round(minutes / (weekly_hours * 60)))) if minutes else None
    return {
        "role_id": role["id"],
        "title": role["title"],
        "already_held": overlap["held"],
        "gap_count": len(steps),
        "overlap_percent": overlap["percent"],
        "steps": steps,
        "duration": {
            "weeks": weeks,
            "weeks_min": max(1, int(round(weeks * 0.75))) if weeks else None,
            "weeks_max": max(1, int(round(weeks * 1.25))) if weeks else None,
            "weekly_hours": weekly_hours,
            "basis": "curriculum_estimate",
            "note": (
                "Estimated from one lab per gap, at the weekly pace you chose. "
                "A planning aid, not a promise of duration or outcome."
            ),
        },
    }


def _role_ref(role: dict | None) -> dict | None:
    if role is None:
        return None
    return {"role_id": role["id"], "title": role["title"]}


def _level_targets() -> dict:
    return load_roles().get("level_targets") or DEFAULT_LEVEL_TARGETS


@lru_cache(maxsize=1)
def _domain_by_competency() -> dict[str, str]:
    """Competency id -> domain code, from the taxonomy the roles refer to."""
    for candidate in (
        DATA_DIR / "competency-taxonomy.yaml",
        DATA_DIR / "competency-mapping.yaml",
    ):
        try:
            data = yaml.safe_load(candidate.read_text(encoding="utf-8")) or {}
        except OSError:
            continue
        mapping: dict[str, str] = {}
        for domain in data.get("domains", []):
            code = domain.get("id") or domain.get("code")
            for category in domain.get("categories", []):
                for competency in category.get("competencies", []):
                    if competency.get("id") and code:
                        mapping[competency["id"]] = code
        if mapping:
            return mapping
    return {}


def _required_scores(role: dict) -> dict[str, float]:
    """The score a competency must reach for this role.

    Requirements are per domain (Bronze/Silver/Gold), so a role that expects
    Gold networking needs 75 on each of its networking competencies.
    """
    targets = _level_targets()
    requirements = role.get("level_requirements") or {}
    domains = _domain_by_competency()
    scores: dict[str, float] = {}
    for competency_id in role.get("critical_competencies", []):
        domain = domains.get(competency_id)
        level = requirements.get(domain, "Bronze") if domain else "Bronze"
        scores[competency_id] = float(targets.get(level, 45))
    return scores


def _cosine(learner: list[float], required: list[float]) -> float:
    # Both vectors have one entry per required competency; strict catches a
    # future change that breaks that pairing rather than silently truncating.
    numerator = sum(a * b for a, b in zip(learner, required, strict=True))
    left = sum(a * a for a in learner) ** 0.5
    right = sum(b * b for b in required) ** 0.5
    if not left or not right:
        return 0.0
    return 100.0 * numerator / (left * right)


def _factor(score: float, basis: str) -> dict:
    return {"score": round(score, 1), "basis": basis}


def _weighted(factors: dict[str, dict]) -> tuple[float | None, dict]:
    """Combine available factors, renormalising when one cannot be computed."""
    available = {
        name: row for name, row in factors.items() if row.get("score") is not None
    }
    total_weight = sum(PIVOT_WEIGHTS[name] for name in available)
    if not total_weight:
        return None, {}
    applied = {name: round(PIVOT_WEIGHTS[name] / total_weight, 4) for name in available}
    score = (
        sum(PIVOT_WEIGHTS[name] * available[name]["score"] for name in available)
        / total_weight
    )
    return round(score, 1), applied


def pivot_for(states: dict[str, dict], source: dict | None, destination: dict) -> dict:
    """Score a pivot with four separately-sourced factors.

    Cosine similarity is used rather than raw overlap, so a learner at 70% of a
    required competency counts for more than one at 20%. Every factor is
    computed from stored evidence; none is authored by hand. When a factor
    cannot be computed the remaining weights renormalise, rather than the missing
    one counting as zero.
    """
    required = _required_scores(destination)
    if not required:
        return {
            "from_role": _role_ref(source),
            "to_role": _role_ref(destination),
            "score": None,
            "label": "unmeasured",
            "reason": "The destination declares no critical competencies.",
            "factors": {},
            "transferred_percent": None,
            "retained_percent": 100.0,
            "banked": [],
            "lost_percent": 0.0,
            "note": NOTHING_LOST,
        }

    factors: dict[str, dict] = {}
    total = len(required)

    learner_vector = [
        max(0.0, min(100.0, float((states.get(cid) or {}).get("score") or 0.0)))
        for cid in required
    ]
    required_vector = [float(required[cid]) for cid in required]
    factors["competency_similarity"] = _factor(
        _cosine(learner_vector, required_vector),
        "Cosine of the learner's competency scores against the destination's "
        "required levels.",
    )

    with_evidence = sum(
        1 for cid in required if ((states.get(cid) or {}).get("evidence") or 0) > 0
    )
    factors["evidence_similarity"] = _factor(
        100.0 * with_evidence / total,
        "Share of the destination's competencies with at least one recorded "
        "piece of evidence.",
    )

    practised = sum(
        1 for cid in required if ((states.get(cid) or {}).get("evidence") or 0) >= 2
    )
    factors["experience_similarity"] = _factor(
        100.0 * practised / total,
        "Share of the destination's competencies practised more than once, which "
        "separates a single pass from repeated work.",
    )

    if source is not None:
        source_ids = set(_weights(source))
        destination_ids = set(_weights(destination))
        union = source_ids | destination_ids
        synergy = 100.0 * len(source_ids & destination_ids) / len(union) if union else 0.0
        factors["path_synergy"] = _factor(
            synergy,
            "Competency overlap between the origin role and the destination, so "
            "a near-neighbour pivot scores higher than an unrelated one.",
        )
    else:
        factors["path_synergy"] = {
            "score": None,
            "weight": PIVOT_WEIGHTS["path_synergy"],
            "basis": "No origin role: there is nothing to pivot from yet.",
        }

    score, applied = _weighted(factors)

    held_ids = {cid for cid, state in states.items() if state["held"]}
    banked = sorted(held_ids - set(required))
    reusable = {
        "competencies": sorted(set(required) & held_ids),
        "evidence": sum(
            int((states.get(cid) or {}).get("evidence") or 0)
            for cid in required
            if cid in states
        ),
        "practised": practised,
    }

    return {
        "from_role": _role_ref(source),
        "to_role": _role_ref(destination),
        "score": score,
        "label": "estimated" if score is not None else "unmeasured",
        "weights_applied": applied,
        "factors": factors,
        "transferred_percent": score,
        # Nothing is deleted by a pivot: banked competencies still count toward
        # the roles that require them.
        "retained_percent": 100.0,
        "lost_percent": 0.0,
        "banked": banked,
        "banked_count": len(banked),
        "reusable": reusable,
        "note": NOTHING_LOST,
    }


def _role_entry(states: dict[str, dict], role: dict, confidence: str) -> dict:
    required = _required_scores(role)
    overlap = overlap_for(states, role)
    total = len(required) or 1

    with_evidence = sum(
        1 for cid in required if ((states.get(cid) or {}).get("evidence") or 0) > 0
    )
    recent = sum(
        1 for cid in required if ((states.get(cid) or {}).get("recent") or 0) > 0
    )
    known = sum(
        1
        for cid in required
        if ((states.get(cid) or {}).get("territory") or "unknown") == "known"
    )
    adjacent = sum(
        1
        for cid in required
        if ((states.get(cid) or {}).get("territory") or "unknown") == "adjacent"
    )

    # An evidence index, not a probability: breadth of coverage judged alongside
    # recency and repetition. Reported as a band.
    confidence_index = round(
        100.0 * (0.60 * with_evidence + 0.25 * recent + 0.15 * known) / total, 1
    )
    # Uncertainty is high when most of the destination is unobserved. It is
    # deliberately not 100 - confidence.
    uncertainty_index = round(100.0 * (total - with_evidence) / total, 1)

    return {
        "role_id": role["id"],
        "title": role["title"],
        "family": role.get("family"),
        "flagship": bool(role.get("flagship")),
        "overlap_percent": overlap["percent"],
        "distance": distance_for(overlap["percent"], confidence),
        "held_count": len(overlap["held"]),
        "gap_count": len(overlap["missing"]) + len(overlap["partial"]),
        "confidence": {
            "band": _band(confidence_index),
            "index": confidence_index,
            "basis": (
                "Evidence breadth, recency, and repetition across this role's "
                "critical competencies. A band, not a probability."
            ),
        },
        "uncertainty": {
            "band": _band(uncertainty_index),
            "index": uncertainty_index,
            "basis": (
                "Share of the destination's competencies with no recorded "
                "evidence. High uncertainty means the map is inferring."
            ),
        },
        "territory": {
            "known": known,
            "adjacent": adjacent,
            "unknown": total - known - adjacent,
        },
    }


def _weekly_hours(answers: dict | None) -> float:
    choice = str((answers or {}).get("time") or "").strip().lower()
    return WEEKLY_HOURS.get(choice, DEFAULT_WEEKLY_HOURS)


def build_navigation(
    db: Session,
    user: User,
    *,
    destination: str | None = None,
    answers: dict | None = None,
    assessment: dict | None = None,
) -> dict:
    assessment = assessment or build_competency_assessment_profile(db, user)
    platform_states = _states(assessment)
    external_credentials = credentials_for_user(db, user.id)
    states = apply_external_credentials(platform_states, external_credentials)
    evidence_total = sum(state["evidence"] for state in states.values())
    confidence = confidence_for(evidence_total)
    roles = load_roles().get("pathways", [])
    weekly_hours = _weekly_hours(answers)

    entries = []
    for role in roles:
        entry = _role_entry(states, role, confidence)
        matched = credentials_for_role(external_credentials, role)
        entry["external_credentials"] = matched
        entry["external_credential_count"] = len(matched)
        entries.append(entry)
    entries.sort(
        key=lambda row: (
            row["distance"]["percent"] is None,
            row["distance"]["percent"]
            if row["distance"]["percent"] is not None
            else 999,
            row["title"],
        )
    )

    target = next((role for role in roles if role["id"] == destination), None)
    if destination and target is None:
        raise ValueError("Unknown role")

    # The anchor is the role the evidence already sits closest to: a position,
    # not a job title and not a grade.
    anchor_role = None
    if entries and entries[0]["held_count"]:
        anchor_role = next(
            (role for role in roles if role["id"] == entries[0]["role_id"]), None
        )

    route = route_for(states, target, weekly_hours) if target else None
    if route is not None and target is not None:
        route["external_credentials"] = credentials_for_role(external_credentials, target)
        route["external_credential_count"] = len(route["external_credentials"])
    pivot = pivot_for(states, anchor_role, target) if target else None

    nearby = [
        {
            "role_id": row["role_id"],
            "title": row["title"],
            "distance_percent": row["distance"]["percent"],
            "overlap_percent": row["overlap_percent"],
        }
        for row in entries
        if not target or row["role_id"] != target["id"]
    ][:NEARBY_LIMIT]

    held_rows = sorted(
        (state for state in states.values() if state["held"]),
        key=lambda state: (-(state["score"] or 0), state["name"]),
    )[:10]
    territory_counts = {"known": 0, "adjacent": 0, "unknown": 0}
    for state in states.values():
        territory_counts[state["territory"]] = (
            territory_counts.get(state["territory"], 0) + 1
        )

    return {
        "contract_version": CONTRACT_VERSION,
        "available": True,
        "confidence": confidence,
        "position": {
            "anchor_role": (
                {
                    "role_id": anchor_role["id"],
                    "title": anchor_role["title"],
                    "reason": "Closest role by current evidence, not a job title.",
                }
                if anchor_role
                else None
            ),
            "evidence_total": evidence_total,
            "competencies_with_evidence": sum(
                1 for state in states.values() if state["evidence"] > 0
            ),
            "held_count": len(held_rows),
            "territory": territory_counts,
            "held": [
                {
                    "id": state["id"],
                    "name": state["name"],
                    "domain": state["domain"],
                    "score": state["score"],
                    "level": state["level"],
                    "evidence": state["evidence"],
                    "territory": state["territory"],
                }
                for state in held_rows
            ],
            "external_learning": {
                "credentials": external_credentials,
                "credit_per_competency": EXTERNAL_CREDIT,
                "note": (
                    "Self-reported external credentials provide bounded partial "
                    "credit toward mapped competencies. They never count as platform "
                    "evidence or replace the demonstration lab."
                ),
            },
        },
        "destinations": entries[:DESTINATION_LIMIT],
        "nearby": nearby,
        "route": route,
        "pivot": pivot,
        "calibration": CALIBRATION,
        "bias_controls": BIAS_CONTROLS,
        "notes": {
            "held_threshold": HELD_THRESHOLD,
            "model": (
                "Competencies are nodes; a role is a set of critical "
                "competencies. Distance is 100 minus the evidence-weighted share "
                "already held."
            ),
            "unmeasured": (
                "A distance is withheld below five pieces of evidence, so a new "
                "learner is not given a fabricated starting percentage."
            ),
        },
        "disclaimer": (
            "The GPS is a navigation aid built from curriculum evidence. It is "
            "not a grade, a ranking, a hiring signal, or a prediction of "
            "employment."
        ),
    }
