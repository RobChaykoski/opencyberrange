# OpenGRC evidence integration examples

Concrete payload shapes for the boundary described in
[the ecosystem map](ECOSYSTEM-TOOLING-MAP.md) and
[privacy and data flow](PRIVACY-DATA-FLOW.md). OpenGRC is the system of record
for controls, risks, audits, and exceptions; the platform supplies aggregate
training evidence.

## Contract rules

1. **No learner rows.** Counts, percentages, stable identifiers, and hashes only.
2. **Stable identifiers.** Use control, framework, track, and lab IDs that do not
   change between releases. Never use display names as keys.
3. **Period is explicit.** Every bundle names its start and end date.
4. **Hashes are reproducible.** A workbook or report artifact is referenced by
   SHA-256, not attached.
5. **One framework first.** Start with a small control set; do not build a GRC
   clone.

## Example 1 — training completion for one control

Maps a track or course to an awareness/training control.

```json
{
  "schema": "ocr.training-evidence/1",
  "institution": "inst_example",
  "period": {"start": "2026-09-01", "end": "2026-12-15"},
  "control": {
    "framework": "NIST-CSF-2.0",
    "id": "PR.AT-01",
    "title": "Personnel are provided awareness and training"
  },
  "training": {
    "source": "course",
    "id": "course_beginning_cyber_01",
    "title": "Beginning Cybersecurity"
  },
  "aggregate": {
    "assigned": 42,
    "started": 38,
    "completed": 31,
    "completion_rate": 73.8,
    "median_minutes": 46,
    "suppressed": false
  },
  "artifact_hash": "sha256:8f14e45fceea167a5a36dedd4bea2543",
  "generated_at": "2026-12-15T18:00:00Z"
}
```

`completion_rate` uses `completed / assigned`; the denominator is always stated.
If the cohort is below the minimum, `suppressed` is `true` and the aggregate
counts are omitted rather than shown as zero.

## Example 2 — control coverage across a curriculum

Shows which labs develop the competency behind a control, without exposing
individual results.

```json
{
  "schema": "ocr.control-coverage/1",
  "framework": "ISO/IEC-27001:2022",
  "controls": [
    {
      "id": "A.7.2.2",
      "title": "Information security awareness, education and training",
      "covered_by": [
        {"track": "beginning-cybersecurity", "labs": 18, "competencies": 12},
        {"track": "network", "labs": 24, "competencies": 18}
      ],
      "evidence_types": ["flag", "workbook", "quiz"],
      "review_status": "reviewed"
    }
  ]
}
```

Clause references are citations. Do not reproduce ISO text; the licence does not
permit it.

## Example 3 — an artifact hash instead of a file

A workbook or board briefing stays with the learner; OpenGRC receives a reference
it can verify.

```json
{
  "schema": "ocr.artifact-reference/1",
  "artifact": {
    "kind": "workbook",
    "id": "wb_linux_2_3",
    "sha256": "3b1f...c9a2",
    "bytes": 48213
  },
  "competencies": ["LIN-011", "LIN-015"],
  "review": {"status": "accepted", "rubric_version": "2026.1"},
  "period": {"start": "2026-09-01", "end": "2026-12-15"}
}
```

No learner identifier is present. If OpenGRC needs to tie an artifact to a person
for an institutional audit, that link stays inside the institution's records, not
in the aggregate bundle.

## Example 4 — leadership exercise becomes remediation actions

A tabletop's after-action report maps naturally to OpenGRC remediation tasks.

```json
{
  "schema": "ocr.exercise-outcome/1",
  "exercise": {"id": "elmwood-01", "title": "Cyber risk and business survival"},
  "objectives_met": ["risk register produced", "board note produced"],
  "gaps": [
    {"area": "backup", "finding": "no restore test evidence", "severity": "high"},
    {"area": "third-party", "finding": "no supplier risk review", "severity": "medium"}
  ],
  "actions": [
    {"id": "act_001", "owner_role": "operations", "due": "2027-01-31",
     "control": {"framework": "NIST-CSF-2.0", "id": "RC.RP-03"}}
  ]
}
```

Owners are roles, not names. Dates are ISO. The actions are proposals; OpenGRC
remains where they are accepted, assigned, and tracked.

## Example 4 — artifact registry evidence for secure development

Maps registry scan and quarantine decisions to a secure-development control.
Use repository keys, artifact names, versions, and hashes; never include learner
or submitter identities.

```json
{
  "schema": "ocr.artifact-registry-evidence/1",
  "period": {"start": "2026-12-01", "end": "2026-12-15"},
  "control": {
    "framework": "SMALLBIZ",
    "id": "SMALLBIZ-07",
    "title": "Secure Software Development"
  },
  "registry": {
    "tool": "artifact-keeper",
    "version": "1.13.1",
    "repositories": ["pypi-local", "pypi-all", "docker-proxy"]
  },
  "aggregate": {
    "artifacts_scanned": 18,
    "quarantined": 2,
    "unsigned_releases": 0,
    "policy_failures": 1
  },
  "artifacts": [
    {"name": "acme-utils", "version": "1.4.0", "sha256": "sha256:...", "scan_grade": "A", "policy": "pass"},
    {"name": "acme-utilz", "version": "1.4.1", "sha256": "sha256:...", "scan_grade": "F", "policy": "quarantined"}
  ],
  "generated_at": "2026-12-15T18:00:00Z"
}
```

`quarantined` counts artifacts the policy blocked, not findings. Scan grades and
policy decisions are artifact-level evidence for the control; they do not prove
the control operates for every release.

## Framework mapping examples

| Training evidence | Typical control | Caveat |
|---|---|---|
| Course completion with assessment | NIST CSF PR.AT-01 | Awareness, not competence |
| Lab completion with artifact | NIST SP 800-53 AT-2 | Training record, not certification |
| Workbook evidence with rubric | ISO/IEC 27001 A.7.2.2 | Cite the clause; do not quote it |
| Instructor-reviewed artifact | SOC 2 CC1.4 | Supports the control; does not prove it |
| Tabletop after-action report | NIST CSF RC.RP | Exercise evidence, not a live incident record |

## Anti-patterns

- Sending a CSV of learners "so OpenGRC can aggregate it" — the aggregation
  belongs here, before the boundary.
- Using a display name as an identifier; it changes and it can be personal data.
- Claiming compliance from completion counts. Completion is one input to a
  control; auditors ask for the control's design and operation.
- Bundling CIS or ISO text into the export. Licence terms differ; cite, do not
  copy.
