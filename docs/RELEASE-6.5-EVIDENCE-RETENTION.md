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

## Learner-selected data contract

The learner chooses the data mode. The organization chooses which modes it can
support. Neither choice is silent.

### Modes

| Mode | Learner gets | Institution keeps | Optional uses |
|---|---|---|---|
| **A - Standard institutional** | Grading, feedback, credential, portfolio | Accepted artifacts and decisions per retention matrix | Portfolio publication; no research without a per-request approval |
| **B - Learner-controlled** | Grading and feedback; portfolio owned by the learner | Minimum needed to grade and to meet legal/safety duties; accepted artifacts only, not raw activity | None by default |
| **C - Opt-out of the course contract** | No institutional record beyond a legal-minimum enrollment record; learner manages their own evidence | Legal minimum only | None |

### Organizational support matrix

A course declares, **before enrolment**, which modes it supports and what each
mode means for the learner:

```yaml
course_data_contract:
  version: 1.0.0
  supported_modes: [A, B]
  default_mode: A
  unsupported_mode_consequences:
    C: >-
      This course cannot grade or credential a learner who opts out of the
      institutional record, because assessment evidence would not be retained
      or verifiable. A learner may still attend as an ungraded participant if
      the instructor approves.
  required_processing:
    - grading
    - platform_security
    - legal_obligation
```

The organization may opt out of supporting a mode. It may not pretend to support
it and then degrade the learner quietly.

### Consent record

Consent is versioned and purpose-scoped, not a single checkbox:

```yaml
learner_consent:
  learner: internal-reference
  contract_version: 1.0.0
  mode: B
  purposes:
    grading: required
    institutional_retention: declined
    portfolio_publication: granted
    organizational_memory: declined
  granted_at: 2026-11-29T10:00:00Z
  withdrawn_at: null
```

### Rules

- **Essential processing is named.** Grading, platform security, and legal
  obligations are stated as required for the chosen mode. A learner cannot
  consent to a mode the organization cannot deliver.
- **No silent downgrade.** If a learner selects an unsupported mode, the course
  says so at enrolment and offers the supported alternatives. It does not accept
  the choice and fail later.
- **Prospective change.** A learner can move to a stricter mode at any time.
  Future collection and optional uses stop; prior grading records remain unless
  policy or law allows deletion.
- **Artifacts carry purpose.** Each artifact records the purpose it was collected
  for and the mode in force. Access checks test both, not just role.
- **Portfolio is always exportable.** Even in Mode A, the learner can export
  their own signed portfolio without institutional-only fields.
- **Withdrawal is recorded.** Revoking an optional purpose writes an event, and
  retention jobs exclude artifacts whose only purpose was revoked.
- **Research is per request, never a standing consent.** See below.

### Research requests

There is no blanket research permission and no research copy created at
enrolment. Every study is a separate request that both the institution and the
learner review and accept.

```yaml
research_request:
  id: RR-2027-03
  title: Does evidence-first feedback improve transfer?
  investigator:
    name: internal-reference
    institution: example.edu
  purpose: Evaluate transfer of service-identification competency
  ethics_reference: REB-2027-014
  data_fields:
    - competency_id
    - assessment_level
    - artifact_type
    - course_cohort
    - deidentified_evidence_excerpt
  excluded_fields:
    - username
    - email
    - learner_id
    - raw_credentials
    - free_text_notes
  deidentification: Replace identifiers with study keys; remove free text unless excerpted and approved.
  retention: 24 months after publication
  storage: Separate research store; no production access
  publication: Aggregate results only; no learner-level quotes without a second approval
  withdrawal: Stop future use; prior aggregate results cannot be retracted
  access:
    - investigator
    - ethics_office
  approvals:
    institution:
      status: pending
      reviewer: internal-reference
      decided_at: null
    learner:
      status: pending
      decided_at: null
      guardian_required: false
```

Rules:

- **Both approvals are required** before any row is copied. Institution approval
  is not a substitute for learner approval, and a learner opt-in cannot override
  the institution's refusal.
- **The request is the schema.** Only the fields listed in `data_fields` are
  copied; `excluded_fields` are enforced by the export job, not by convention.
- **Full details to both sides.** The institution and the learner see the same
  purpose, fields, retention, storage, publication plan, risks, and withdrawal
  terms before deciding.
- **Minors and guardians.** If the learner is a minor, guardian approval is
  required in addition to the learner's assent and the institution's approval.
- **No production access.** The research store is separate; investigators do not
  query the live platform.
- **Expiry is automatic.** The dataset is destroyed at the stated retention,
  with an audit event.
- **Publication is limited to what was approved.** Aggregate results only unless
  a second approval covers a specific quotation.
- **Declining has no academic consequence** and is not visible to the instructor
  as a performance signal.


### What the learner is choosing

Not "share everything or nothing", but **which record exists**:

- Mode A: the institution keeps the record and the learner holds a copy.
- Mode B: the learner holds the record; the institution keeps the minimum needed
  to grade and defend the grade.
- Mode C: the institution keeps almost nothing; the learner holds the record and
  the institution may decline to grade or credential.

That is a real choice, and it is enforceable in the data model rather than in a
policy paragraph.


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
- Learner-selected data modes (A/B/C), a versioned consent record, and the
  course support matrix stated before enrolment.
- Per-request research approval with full details to the institution and the
  learner, enforced field lists, a separate store, and automatic expiry.
- Purpose-scoped access checks on evidence queries and exports.
- Signed export for the portfolio and institutional record.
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
