# Career GPS navigation contract

Status: **v1.2, implemented.** Three read-only endpoints over competency
evidence. The map rendering (2D or 3D) is a separate layer that consumes this
contract. Version 1.1 added bounded partial credit for mapped **self-reported
external credentials** and returns them in `position.external_learning` and per
destination/route. Version 1.2 adds additive **evidence depth** (evidence
tiers and freshness bands) to position and route steps, plus the opt-in
`GET /api/navigation/constellation` graph for the 3D constellation view. The
core evidence, confidence, distance, and held semantics are unchanged.

The question has changed from "who am I?" to "where am I, where can I go, and
how do I get there". Cyber DNA remains the evidence engine; this is a view on
top of it, not a second model.

## Endpoints

| Endpoint | Returns |
|---|---|
| `GET /api/navigation/position` | Position, evidence depth, ranked destinations, nearby roles |
| `GET /api/navigation/route/{role_id}` | One destination's ordered route, plus the pivot analysis |
| `GET /api/navigation/constellation` | The opt-in 3D constellation graph: competency nodes, role coordinates, and role-competency edges |

`route` accepts `?time=low|medium|high|intense` to set the weekly pace used for
the duration estimate. Both endpoints require the `cyber_gps` consent purpose
(not granted by default) and return `403` with an `X-Consent-Status` header when
it is revoked.

## Model

Competencies are the nodes. A role is a set of critical competencies plus a
required level per domain. The learner's position is a set of competencies with
a score, an evidence count, and a recency signal.

```
distance = 100 - (evidence-weighted share of the destination already held)
```

Each critical competency contributes `score / 100` of its weight, so partial
progress counts partially. Role files do not weight their competencies, and the
contract does not invent weights — every critical competency counts once.

## Position

```json
"position": {
  "anchor_role": {"role_id": "soc-analyst", "title": "SOC Analyst", "reason": "..."},
  "evidence_total": 47,
  "competencies_with_evidence": 12,
  "held_count": 6,
  "territory": {"known": 4, "adjacent": 7, "unknown": 31},
  "evidence_depth": {
    "tiers": {"unseen": 120, "interest": 2, "knowledge": 1, "practical": 8, "applied": 5, "operational": 2},
    "freshness": {"unmeasured": 122, "current": 6, "aging": 5, "stale": 5}
  },
  "held": [{
    "id": "NET-004", "score": 72.0, "evidence": 3, "territory": "known",
    "evidence_tier": "operational", "freshness": "current",
    "last_practised_at": "2026-12-10T09:30:00"
  }]
}
```

### Evidence depth (v1.2)

Evidence tiers describe how deeply a competency has been practised. They are
additive readings: they never change overlap, confidence, distance, or held.

| Tier | Meaning |
|---|---|
| `unseen` | No platform evidence and no quiz |
| `interest` | Only bounded self-reported external-credential credit |
| `knowledge` | Quiz evidence only, no completed lab |
| `practical` | At least one completed lab |
| `applied` | At least one clean solve (no hints, first attempt) or an advanced/expert lab |
| `operational` | Applied, repeated (3+ completions), and recent (within 30 days) |

Freshness is a band from the most recent completion on the competency:
`current` (≤30 days), `aging` (31–90 days), `stale` (>90 days), or `unmeasured`
when there is no completion. Route steps carry the current `evidence_tier` and
`freshness` of the gap so a learner can see whether a partial competency is
current or fading.

Territory is a chart reading, not a grade: **known** means demonstrated and
repeated (score ≥ 45 and at least two pieces of evidence), **adjacent** means
some evidence exists but the claim is thin, **unknown** means nothing has been
demonstrated.

`anchor_role` is the closest role by evidence — a position, not a job title.
It is `null` until something is held.

## Destinations

```json
{
  "role_id": "threat-hunter",
  "overlap_percent": 41.2,
  "distance": {"percent": 58.8, "label": "estimated", "confidence": "moderate"},
  "confidence": {"band": "moderate", "index": 44.0, "basis": "..."},
  "uncertainty": {"band": "high", "index": 66.7, "basis": "..."},
  "territory": {"known": 2, "adjacent": 3, "unknown": 7}
}
```

Three separate numbers, never one:

- **overlap** — how much of the destination the evidence already covers.
- **confidence** — an evidence index over breadth, recency, and repetition.
  **A band, not a probability.** Nothing here claims a learner will succeed.
- **uncertainty** — the share of the destination with no evidence at all. It is
  deliberately *not* `100 - confidence`: a learner can be confident about the
  parts they have touched and still be uncertain about the rest.

## Distance, and when there is none

Below five pieces of evidence the distance is withheld:

```json
"distance": {
  "percent": null,
  "label": "unmeasured",
  "confidence": "unmeasured",
  "reason": "No competency evidence yet. Complete one exercise and the map will place you, rather than guess."
}
```

This is the "unmeasured, not zero" rule. A new learner gets a map with no
starting percentage, which is honest, rather than `0%` to every role, which is
a false claim about a person who has not started.

## Route

```json
"route": {
  "role_id": "threat-hunter",
  "gap_count": 9,
  "steps": [
    {"order": 1, "competency_id": "TH-003", "competency": "Detection Engineering",
     "have_percent": null, "labs": [{"slug": "detection-1-1-windows-event-triage", "minutes": 90}],
     "minutes": 90}
  ],
  "duration": {"weeks": 6, "weeks_min": 5, "weeks_max": 8, "weekly_hours": 3.5,
               "basis": "curriculum_estimate"}
}
```

Steps are ordered by domain then competency id, and each names one lab drawn
from the 223 competency contracts, shortest first, so the first step is
reachable today. The duration is `sum(first lab minutes) / weekly hours` and is
labelled a curriculum estimate — a planning aid, not a promise.

## Pivot

```json
"pivot": {
  "from_role": {"role_id": "soc-analyst"},
  "to_role": {"role_id": "cloud-security-analyst"},
  "score": 63.4,
  "factors": {
    "competency_similarity": {"score": 52.0, "basis": "Cosine of ..."},
    "evidence_similarity":   {"score": 65.0, "basis": "Share with evidence ..."},
    "experience_similarity": {"score": 72.0, "basis": "Practised more than once ..."},
    "path_synergy":          {"score": 80.0, "basis": "Overlap between roles ..."}
  },
  "weights_applied": {"competency_similarity": 0.40, "evidence_similarity": 0.25,
                      "experience_similarity": 0.20, "path_synergy": 0.15},
  "transferred_percent": 63.4,
  "retained_percent": 100.0,
  "lost_percent": 0.0,
  "banked": ["WIN-001"],
  "reusable": {"competencies": ["NET-004"], "evidence": 18, "practised": 5}
}
```

Four factors, each computed from stored data:

| Factor | Weight | Computed from |
|---|---:|---|
| Competency similarity | 0.40 | Cosine of learner scores against required levels |
| Evidence similarity | 0.25 | Share of destination competencies with any evidence |
| Experience similarity | 0.20 | Share practised more than once |
| Path synergy | 0.15 | Competency overlap between origin and destination roles |

When a factor cannot be computed — no origin role yet, for instance — the
remaining weights renormalise and `weights_applied` shows the result. A missing
factor never counts as zero.

`transferred_percent` is what counts toward the destination. `retained_percent`
is 100 and `lost_percent` is 0 by construction: banked competencies are not
deleted, they still count toward the roles that require them, and they stay in
the learner's record.

## Constellation (v1.2)

`GET /api/navigation/constellation` returns the graph consumed by the opt-in 3D
constellation on the Career GPS charts. It is fetched only when the learner
opens that view, so the position payload stays small. The response contains:

- `nodes`: one entry per competency with `id`, `name`, `domain`, `score`,
  `evidence`, `territory`, `evidence_tier`, `freshness`, and deterministic
  `x`, `y`, `z` coordinates clustered by domain;
- `roles`: one entry per pathway with `id`, `title`, `family`, `flagship`,
  `required` competency ids, `distance_percent`, `overlap_percent`, and `x`,
  `y`, `z` at the centroid of its critical competencies;
- `edges`: role-to-competency pairs for the required competencies;
- `summary`: counts of competencies, evidenced competencies, roles, edges, and
  tier totals;
- `legend` and `disclaimer`.

Coordinates are descriptive navigation aids, not a measurement. The frontend
renders the graph as an SVG with no new dependency, loads the component lazily
behind an opt-in button, supports drag, arrow keys,
`+`/`-` zoom, and `Home` reset, disables auto-rotation under reduced-motion,
and always provides an accessible list view of roles and held competencies.

## Calibration

```json
"calibration": {
  "available": false,
  "reason": "Calibration compares predicted routes against observed outcomes. This deployment has no completed-route history ...",
  "required_inputs": ["predicted duration", "destination reached", "route start and end dates"]
}
```

Not implemented, and declared rather than estimated. A calibration figure is
only meaningful once routes have been recommended, followed, and closed. It then
has to be computed from those outcomes and suppressed below the minimum cohort
size.

## Bias controls

Shipped in every response as a contract statement:

- **Demographics.** The builder receives competency evidence and optional
  interest answers. Age, gender, ethnicity, and location are not read.
- **Performance over credentials.** Demonstrated evidence is primary.
  Self-reported external credentials are mapped and provide bounded partial
  credit toward overlap; they never count as platform evidence, confidence, a
  held competency, or a hiring signal.
- **Popularity.** Ordering is by measured overlap, never by how many learners
  chose a role.
- **Survivorship.** Abandoned and pivoted routes stay in the record.
- **Exploration.** `nearby` deliberately includes adjacent roles.

## Deliberately deferred

| Idea | Why it waits |
|---|---|
| Bayesian updating per competency | Requires a prior that can be defended |
| Confidence calibrated against outcomes | Needs closed route outcomes and a cohort above the suppression floor |
| "Similar learners" recommendations | Would expose peer data at a cohort of four learners. Blocked by the small-cohort suppression rule |
| Route success probability | Cannot be calibrated yet; showing one would be a promise |
| Single composite reliability score | Would multiply several uncalibrated numbers by invented weights. Bands are shown separately instead |

Evidence-quality tiers and freshness bands shipped in v1.2 as additive depth
readings (they do not change overlap, distance, or confidence). Evidence decay
by age is shown as the freshness band; applying decay to a score would need
outcome calibration first.

## External credentials (v1.1)

A learner may record outside courses or certifications in Profile -> Career
GPS. The credential maps to competency ids through
`learning-opportunities.yaml`. For each mapped competency with no platform
score (or a score below 35), the navigation engine uses a bounded **35/100**
credit for overlap, territory, and pivot similarity:

- It stays below the Bronze held line (**45**), so it never makes a competency
  "held" on its own and does not replace the demonstration lab in a route.
- It does not change the competency's evidence count; confidence and
  uncertainty still come from platform evidence only.
- The response labels it clearly and carries the credential titles in
  `position.external_learning.credentials`, destination `external_credentials`,
  and route step `external_credentials`.

External credentials are therefore a planning aid, not verified evidence or a
hiring signal.

## Testing

`tests/test_navigation.py` pins the semantics: partial credit is weighted,
distance is withheld when unmeasured, weights renormalise, nothing is lost on a
pivot, a neighbouring role scores higher synergy than an unrelated one, and the
endpoints are consent-gated.
