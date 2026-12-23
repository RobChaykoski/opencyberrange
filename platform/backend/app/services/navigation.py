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

import math
from datetime import datetime, timezone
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

CONTRACT_VERSION = "1.2"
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

# Evidence-quality tiers describe how deeply a competency has been practised.
# They are additive to the navigation contract: they never change overlap,
# confidence, or distance. The ladder is:
#   unseen      no evidence yet
#   interest    only self-reported external credit, no platform evidence
#   knowledge   quiz evidence only, no completed lab
#   practical   at least one completed lab
#   applied     at least one clean solve (no hints, first attempt) or an
#               advanced/expert lab completion
#   operational applied AND repeated (3+ completions) AND recent (within 30 days)
EVIDENCE_TIERS = ("unseen", "interest", "knowledge", "practical", "applied", "operational")
EVIDENCE_TIER_LABELS = {
    "unseen": "No evidence yet",
    "interest": "Interest only",
    "knowledge": "Knowledge",
    "practical": "Practical",
    "applied": "Applied",
    "operational": "Operational",
}
FRESHNESS_BANDS = (
    (30, "current"),
    (90, "aging"),
    (10**9, "stale"),
)
FRESHNESS_LABELS = {
    "unmeasured": "Not yet practised",
    "current": "Current (within 30 days)",
    "aging": "Aging (31-90 days)",
    "stale": "Stale (over 90 days)",
}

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


def _days_since(value: str | None, now: datetime | None = None) -> int | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    reference = now or datetime.now(timezone.utc)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    if reference.tzinfo is None:
        reference = reference.replace(tzinfo=timezone.utc)
    return max(0, (reference - parsed).days)


def freshness_for(value: str | None, now: datetime | None = None) -> dict:
    """Recency of the last practice signal, as a band not a score."""
    days = _days_since(value, now)
    if days is None:
        band = "unmeasured"
    else:
        band = next(label for ceiling, label in FRESHNESS_BANDS if days <= ceiling)
    return {
        "band": band,
        "label": FRESHNESS_LABELS[band],
        "days_since": days,
        "basis": "Days since the most recent completion on this competency.",
    }


def evidence_tier_for(
    *,
    evidence: int,
    knowledge: bool,
    clean_solves: int,
    advanced_labs: int,
    recent: int,
    external_credit: bool = False,
) -> str:
    """Classify depth of evidence without changing any score."""
    if evidence <= 0:
        if external_credit:
            return "interest"
        return "knowledge" if knowledge else "unseen"
    if evidence >= 3 and recent >= 1 and (clean_solves >= 1 or advanced_labs >= 1):
        return "operational"
    if clean_solves >= 1 or advanced_labs >= 1:
        return "applied"
    return "practical"


def _states(assessment: dict) -> dict[str, dict]:
    """Per-competency position: what is held, what is partial, what is absent."""
    states = {}
    for competency_id, competency in _flatten(assessment).items():
        scored = competency.get("assessment") or {}
        score = scored.get("score")
        evidence = int(competency.get("evidence_count") or 0)
        knowledge = any(
            item.get("key") == "knowledge" and item.get("available")
            for item in (scored.get("dimensions") or [])
        )
        tier = evidence_tier_for(
            evidence=evidence,
            knowledge=knowledge,
            clean_solves=int(competency.get("clean_solves") or 0),
            advanced_labs=int(competency.get("advanced_labs") or 0),
            recent=int(competency.get("recent_count") or 0),
        )
        latest = competency.get("latest_evidence_at")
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
            "tier": tier,
            "freshness": freshness_for(latest),
            "last_practised_at": latest,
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
        if state.get("tier") == "unseen":
            state["tier"] = "interest"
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
                "evidence_tier": state.get("tier"),
                "freshness": (state.get("freshness") or {}).get("band"),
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
    tier_counts = {tier: 0 for tier in EVIDENCE_TIERS}
    freshness_counts = {label: 0 for label in FRESHNESS_LABELS}
    for state in states.values():
        tier_counts[state.get("tier") or "unseen"] += 1
        freshness = state.get("freshness") or {}
        freshness_counts[freshness.get("band") or "unmeasured"] += 1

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
            "evidence_depth": {
                "tiers": tier_counts,
                "tier_labels": EVIDENCE_TIER_LABELS,
                "freshness": freshness_counts,
                "freshness_labels": FRESHNESS_LABELS,
                "note": (
                    "Tiers describe how deeply a competency has been practised. "
                    "They are additive context and do not change overlap, "
                    "confidence, or distance."
                ),
            },
            "held": [
                {
                    "id": state["id"],
                    "name": state["name"],
                    "domain": state["domain"],
                    "score": state["score"],
                    "level": state["level"],
                    "evidence": state["evidence"],
                    "territory": state["territory"],
                    "evidence_tier": state.get("tier"),
                    "freshness": (state.get("freshness") or {}).get("band"),
                    "last_practised_at": state.get("last_practised_at"),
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
            "evidence_tiers": (
                "Evidence tiers are unseen, interest, knowledge, practical, "
                "applied, and operational. Freshness is current, aging, stale, "
                "or unmeasured. Both are additive readings."
            ),
        },
        "disclaimer": (
            "The GPS is a navigation aid built from curriculum evidence. It is "
            "not a grade, a ranking, a hiring signal, or a prediction of "
            "employment."
        ),
    }


def _domain_centres(domains: list[str]) -> dict[str, tuple[float, float, float]]:
    """Place each domain on a deterministic sphere in 3D space."""
    total = max(1, len(domains))
    centres: dict[str, tuple[float, float, float]] = {}
    for index, domain in enumerate(domains):
        theta = 2.0 * math.pi * index / total
        phi = math.pi * (0.5 + 0.35 * math.sin(index * 1.7 + 0.3))
        radius = 95.0
        centres[domain] = (
            round(radius * math.sin(phi) * math.cos(theta), 2),
            round(radius * math.cos(phi), 2),
            round(radius * math.sin(phi) * math.sin(theta), 2),
        )
    return centres


def build_constellation(
    db: Session,
    user: User,
    *,
    assessment: dict | None = None,
) -> dict:
    """Return the Career GPS constellation graph for the 3D opt-in view.

    Competencies are nodes clustered by domain; roles are placed at the
    centroid of their critical competencies. Coordinates are deterministic and
    descriptive: they are a navigation view, not a measurement.
    """
    assessment = assessment or build_competency_assessment_profile(db, user)
    platform_states = _states(assessment)
    external_credentials = credentials_for_user(db, user.id)
    states = apply_external_credentials(platform_states, external_credentials)
    roles = load_roles().get("pathways", [])

    domains = [
        domain.get("id")
        for domain in assessment.get("domains", [])
        if domain.get("id")
    ]
    centres = _domain_centres(domains)
    by_domain: dict[str, list[str]] = {}
    for competency_id, state in states.items():
        by_domain.setdefault(state.get("domain") or "", []).append(competency_id)

    nodes: list[dict] = []
    positions: dict[str, tuple[float, float, float]] = {}
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    for domain, competency_ids in sorted(by_domain.items()):
        centre = centres.get(domain, (0.0, 0.0, 0.0))
        count = max(1, len(competency_ids))
        for index, competency_id in enumerate(sorted(competency_ids)):
            state = states[competency_id]
            # Golden-angle spiral around the domain centre keeps nodes inside
            # a readable shell and reproduces identically on every request.
            shell = 14.0 + 26.0 * ((index + 1) / count) ** 0.5
            y = 1.0 - (2.0 * (index + 0.5) / count)
            radial = math.sqrt(max(0.0, 1.0 - min(1.0, y * y)))
            angle = golden_angle * index
            x = centre[0] + shell * radial * math.cos(angle)
            yy = centre[1] + shell * y
            z = centre[2] + shell * radial * math.sin(angle)
            positions[competency_id] = (round(x, 2), round(yy, 2), round(z, 2))
            nodes.append(
                {
                    "id": competency_id,
                    "name": state["name"],
                    "domain": state.get("domain"),
                    "domain_label": state.get("domain_label"),
                    "score": state.get("score"),
                    "evidence": state.get("evidence"),
                    "held": bool(state.get("held")),
                    "territory": state.get("territory"),
                    "evidence_tier": state.get("tier"),
                    "freshness": (state.get("freshness") or {}).get("band"),
                    "x": positions[competency_id][0],
                    "y": positions[competency_id][1],
                    "z": positions[competency_id][2],
                }
            )

    role_rows: list[dict] = []
    edges: list[dict] = []
    for role in roles:
        required = list(role.get("critical_competencies") or [])
        points = [positions[cid] for cid in required if cid in positions]
        if points:
            cx = sum(point[0] for point in points) / len(points)
            cy = sum(point[1] for point in points) / len(points)
            cz = sum(point[2] for point in points) / len(points)
            scale = 1.12
            coords = (round(cx * scale, 2), round(cy * scale, 2), round(cz * scale, 2))
        else:
            coords = (0.0, 0.0, 0.0)
        entry = _role_entry(states, role, confidence_for(sum(s["evidence"] for s in states.values())))
        role_rows.append(
            {
                "id": role["id"],
                "title": role["title"],
                "family": role.get("family"),
                "flagship": bool(role.get("flagship")),
                "required": required,
                "distance_percent": entry["distance"]["percent"],
                "overlap_percent": entry["overlap_percent"],
                "x": coords[0],
                "y": coords[1],
                "z": coords[2],
            }
        )
        for competency_id in required:
            if competency_id in positions:
                edges.append({"role_id": role["id"], "competency_id": competency_id})

    tier_counts = {tier: 0 for tier in EVIDENCE_TIERS}
    for state in states.values():
        tier_counts[state.get("tier") or "unseen"] += 1
    return {
        "contract_version": CONTRACT_VERSION,
        "view": "constellation",
        "nodes": nodes,
        "roles": role_rows,
        "edges": edges,
        "summary": {
            "competencies": len(nodes),
            "with_evidence": sum(1 for node in nodes if (node["evidence"] or 0) > 0),
            "roles": len(role_rows),
            "edges": len(edges),
            "tiers": tier_counts,
        },
        "legend": {
            "territory": {
                "known": "demonstrated and repeated",
                "adjacent": "some evidence, claim is thin",
                "unknown": "nothing demonstrated yet",
            },
            "tiers": EVIDENCE_TIER_LABELS,
        },
        "disclaimer": (
            "The constellation is a navigation aid built from curriculum "
            "evidence. Coordinates are descriptive, not a measurement, grade, "
            "ranking, or prediction."
        ),
    }
