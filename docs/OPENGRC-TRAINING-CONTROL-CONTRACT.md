# OpenGRC training-to-control contract

Status: **proposed. Control ids are provisional until OpenGRC assigns stable
ones.** The mapping is a proposal from OpenCyberRange; OpenGRC owns the control
catalogue and the decision about what each control requires.

## Purpose

Connect a governance finding to the learning and evidence that address it,
without turning OpenCyberRange into a second GRC database.

```
OpenGRC finding
  -> "Learn why this matters" -> OCR lab
  -> submitted evidence      -> OpenGRC improvement plan
```

## Ownership

| Thing | Owner |
|---|---|
| Control catalogue, Top 10, framework mapping, maturity, risk statements | **OpenGRC** |
| Lab content, competencies, scenario content, evidence collection | **OpenCyberRange** |
| Completion and evidence aggregates (no learner rows) | **OpenCyberRange** |
| Control instances, evidence requests, exceptions, audits | **OpenGRC** |

## What crosses the boundary

The exporter writes `platform/backend/app/data/opengrc-training-map.json`. Each
lab carries only these fields:

| Field | Meaning |
|---|---|
| `slug` | stable OCR lab identifier |
| `title` | human title |
| `track` | OCR track display name |
| `track_slug` | route slug used by `/exercises/<track_slug>` |
| `difficulty` | `beginner`, `intermediate`, `advanced`, `expert` |
| `minutes` | estimated duration |
| `competency_ids` | canonical competency ids and weights from the competency contract |
| `evidence_types` | evidence the lab produces, excluding the flag (a solvability check, not governance evidence) |
| `deep_link` | `/exercises/<track_slug>`; the `slug` field identifies the lab |

Example entry:

```json
{
  "slug": "web-11-9-supply-chain-integrity",
  "title": "DevSecOps: Supply Chain and Artifact Integrity",
  "track": "Web",
  "track_slug": "web",
  "difficulty": "intermediate",
  "minutes": 80,
  "competency_ids": [
    {"id": "WEB-001", "weight": 0.4},
    {"id": "WEB-005", "weight": 0.3}
  ],
  "evidence_types": ["request_and_response", "evidence", "interpretation", "report"],
  "deep_link": "/exercises/web"
}
```

Top-level fields are `schema`, `source`, `status`, `catalogue_owner`,
`proposed_by`, `catalogue`, `controls`, `coverage`, and `boundary`.

## Artifact registry evidence

Artifact Keeper supplies artifact-level evidence for secure-development
controls (proposed `SMALLBIZ-07`): scan grade, policy decision, quarantine
state, and SHA-256 per artifact. Example 4 in
[evidence examples](OPENGRC-EVIDENCE-EXAMPLES.md) is the payload shape. OpenGRC
owns the control instance and the decision to accept it; OCR sends no learner
rows, submitter identities, or raw vulnerability exports.

## What never crosses

- learner identities, emails, cohorts, or submission content;
- flags or answer keys;
- raw risk registers, incident logs, or policies;
- framework identifiers in OCR content (they stay in OpenGRC);
- a duplicate control library.

The exporter's `boundary` block states these as machine-readable booleans, and
the unit test asserts the lab entries only contain the allowlisted fields.

## Mapping source

`platform/backend/app/data/opengrc-control-map.yaml` lists the proposed Top 10
and the labs for each control. Difficulty, minutes, competency ids, and evidence
are **not** repeated there; they are read from `lab.yaml` and the competency
contracts, so those remain the source of truth.

Regenerate and verify:

```bash
python scripts/export-opengrc-training-map.py
python scripts/export-opengrc-training-map.py --check
```

`--check` is the CI gate: change a lab or the mapping and the check fails until
the export is regenerated. Missing labs fail loudly; a lab that no longer exists
cannot silently disappear from the map.

## Coverage and gaps

Each control reports `levels`: beginner, intermediate, advanced, expert, plus
`levels_missing` over beginner/intermediate/advanced. A gap is a content gap,
not an exporter defect. The current gaps are visible in the JSON
(`coverage.controls_with_gaps`) and should be read alongside
`docs/CONTENT-GAP-ANALYSIS.md`.

This is deliberate: the contract must be able to say "we have no advanced lab
for backup and recovery" rather than inventing a mapping.

## The five components

The proposed model for each control has five parts. Four already exist or are
derivable; one does not.

| Component | State |
|---|---|
| OpenGRC control (business view) | OpenGRC |
| OCR learning module (explanation) | **not built** — deeper than a workbook page |
| Leadership scenario (decision) | **not built** — see `LEADERSHIP-ACADEMY.md` |
| Technical lab (hands-on) | exists; mapped here |
| Evidence and governance artifact | exists (`lab_submissions` + rubrics) |

## Change control

1. OpenGRC assigns a stable control id and confirms the goal.
2. Update `opengrc-control-map.yaml` with that id and the lab slugs.
3. Regenerate the map; commit the JSON with the mapping change.
4. Run `export-opengrc-training-map.py --check` in CI.
5. Run `check-content-alignment.py`; it checks the control namespace, deep
   links, competency shape, generated data, and backticked path references. The
   small set of path references that predate the gate is listed in
   `docs/content-alignment-baseline.txt`; new ones fail.
6. If a control has level gaps, record them rather than padding the mapping.

## Open decisions

1. Do the provisional `SMALLBIZ-*` ids become the OpenGRC ids, or does OpenGRC issue
   its own namespace?
2. Does OpenGRC import the JSON, or call an OCR endpoint that serves the same
   document?
3. Which aggregate evidence is useful per control — completion counts, graded
   artifacts, or both?
4. Is the deep link the submission page, or a track page with the lab focused?
5. Does a "Learn why this matters" click count as training evidence, and if so,
   under which consent basis?
