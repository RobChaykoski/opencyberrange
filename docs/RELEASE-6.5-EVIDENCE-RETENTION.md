# Release 6.5 - long-term evidence retention

Status: **design, targeted for the 6.5 merge** (a Release 6 increment, not
Release 7). Release 7's connected journeys and ticket model depend on this
record existing, so it lands first.

## Why 6.5

The platform already collects evidence for a single attempt. An organization
needs something different: **memory**. It must be able to show what it knew,
when, and on what basis, across cohorts, staff turnover, repeat findings, and
audits.

That is not learner surveillance. The org needs the conclusion and the artifact
that supports it; it does not need keystrokes, clipboard contents, raw terminal
history, or plaintext credentials.

## Every artifact answers five questions

| Question | Field |
|---|---|
| Where did it come from? | `origin` (lab, stage, ticket, attempt) |
| Who verified it, and how? | `verification` (automated, instructor, peer) |
| Who may see it? | `sensitivity` (public, course, restricted, regulator) |
| How long do we keep it? | `retention` (attempt, course, program, legal hold) |
| Where does it go next? | `destination` (next ticket, detection, portfolio, archive) |

An artifact that cannot answer all five is a file, not evidence.

## What the organization accumulates

| Class | Examples | Why it persists |
|---|---|---|
| Asset and service history | Host, port, product, version, verification status, host keys | Continuity, change detection, what was known then |
| Identity and credential lineage | Account, role, where the secret was found, validation, rotation | Access decisions, incident reconstruction, least privilege |
| Findings and remediation | Finding, evidence, confidence, impact, control, validation | Audit, repeat findings, appeals |
| Incidents and timelines | Events, attack path, containment, recovery | After-action review, detection tuning |
| Detections and coverage | Rule, log source, false-positive note, coverage gap | Defensive maturity, whether it was seen |
| Decisions and approvals | Accepted finding, reopened stage, revoked unlock | Accountability, handover |
| Competency evidence | Accepted artifacts mapped to competencies | Progression, credentialing, portfolio |
| Capacity and work history | Tickets accepted, completed, abandoned, effort | Workforce planning, fairness, calibration |

## Lifecycle

```
created -> verified -> accepted -> retained -> superseded -> archived -> disposed
```

- **Supersede, do not overwrite.** A re-assessment creates a new version; the
  old one remains queryable.
- **Accepted is a decision**, not a save.
- **Disposal is scheduled and logged**, unless a legal hold applies.
- **As-of views** matter more than current state: what did the org know on the
  day of the incident?

## Retention matrix (starting point)

| Artifact | Default retention | Sensitivity |
|---|---|---|
| Verified asset record | Program duration | Course |
| Configuration finding | Course + 1 year | Course |
| Credential lineage (no secret value) | Course + 1 year | Restricted |
| Security finding and remediation | Course + 3 years | Restricted |
| Attack path and incident timeline | Course + 3 years | Restricted |
| Detection rule and coverage | Program duration | Course |
| Decisions and approvals | Program duration | Restricted |
| Raw credentials, container state | **Do not retain** | - |

Institutions may shorten or extend per policy; the change is recorded.

## Three ownership domains

These must be separated in the data model from the start:

1. **Learner portfolio** - learner-owned, signed, portable.
2. **Institutional record** - retention per policy, instructor/admin access.
3. **Research dataset** - created only for one approved research request, in a
   separate store, from the fields named in that request.

If they are not separated, the first deletion request or research use forces a
rewrite.

## Course data contract and consent

The data mode is chosen **per course**, by the learner, with the organization
declaring which modes it can support before enrolment. The full model - modes
A/B/C, the course contract, versioned consent, per-course independence, and
per-request research approval by both the institution and each learner - is in
[COURSE-DATA-CONTRACT.md](COURSE-DATA-CONTRACT.md).

6.5 provides the mechanism; each course supplies its policy. A learner can hold
Mode A in one course and Mode B in another. Research is never a standing consent:
each study names its courses, fields, retention, storage, and access model, runs
in a clean room by default, and needs an institutional approval per course and an
approval from each learner in it.

## Platform mechanisms

- **Append-only event log** for state changes (the existing evidence ledger is
  the foundation).
- **Content hashes** so a finding can prove the artifact it cited.
- **Artifact IDs with origin and destination**, per the journey contract.
- **Supersession chains**, not mutation.
- **Tenant and campaign isolation** on every query.
- **Signed export** for audits, handover, and portfolios.
- **Retention jobs** that dispose on schedule and log the disposal.
- **Redaction at capture**: store `secret_present: true`, never the secret.

## What 6.5 does not retain

Raw credentials, container or network state, keystrokes, clipboard contents,
unrelated browsing, or personal device data. A flag may remain a completion
marker; it is not organizational evidence.

## Scope

**In 6.5**

- Artifact provenance fields and the five-question record.
- Append-only artifact events with hashes and supersession.
- Per-artifact retention policy and a scheduled disposal job that logs.
- As-of views for findings, assets, and identities.
- The three ownership domains with separate access rules.
- Per-course learner-selected data modes (A/B/C), a versioned consent record, the
  course support matrix stated before enrolment, and per-request research
  approval.
- Per-request research approval with full details to the institution and the
  learner, enforced field lists, a clean-room access model, a separate store, and
  automatic expiry.
- Purpose-scoped access checks on evidence queries and exports. **Implemented
  for the learner export:** `GET /api/evidence/export` refuses a purpose the
  learner's course consent does not allow, names the purpose, and strips
  institutional-only fields from what it returns.
- Signed export for the portfolio and institutional record. **Signature rule:**
  an export may be called signed only when an **instructor's detached GPG
  signature** is attached to the export hash and verified against that
  instructor's registered public key. The platform never stores an instructor's
  private key. Until the signature is attached and verified, the export says
  `signed: false` with no signature field filled in — it never implies an
  authority it does not have. Key registration and verification are the next
  slice.
- Redaction rules at capture.

**Out of 6.5**

- Connected journeys, campaigns, tickets, and capacity (Release 7).
- Cross-org benchmarking and research datasets.
- Automated legal-hold workflow; 6.5 records a hold flag.

## Definition of done

- Every accepted evidence artifact has origin, verification, sensitivity,
  retention, and destination.
- A finding resolves the exact artifact version it cited.
- Re-assessing an asset supersedes the old record and preserves the old view.
- Disposal runs on schedule, skips legal holds, and writes an audit event.
- The learner can export a signed portfolio without institutional-only fields.
- The institution can export its record without learner-private fields.
- No plaintext secret or container state is stored in any evidence table.
- Tenant and campaign isolation are covered by tests.
- Every evidence query and export tests the learner's mode and purpose, not only
  the caller's role.
- A learner can move to a stricter mode, and optional retention stops
  prospectively.
- A course cannot accept an unsupported mode silently; the consequence is
  stated before enrolment.
- No research dataset exists without one approved request record containing both
  the institutional and learner approvals and an ethics reference.
- The research export copies only the request's `data_fields`; excluded fields
  are rejected by test.
- The research dataset is destroyed at its stated retention, with an audit event.

## Relationship to Release 7

6.5 gives the org its memory. Release 7 gives it work: campaigns, tickets,
capacity, and unlocks built on accepted artifacts. Building 7 first would mean
re-deriving provenance and retention later, which is why this merges into 6.x.
