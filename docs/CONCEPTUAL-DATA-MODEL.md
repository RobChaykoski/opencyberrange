# Conceptual data model

What the platform is trying to accomplish, expressed as data rather than tables.
The physical model is in the [data dictionary](DATA-DICTIONARY.md); domain
ownership is described in the onboarding schema notes. This page is for the
reader who needs to understand the shape, not the DDL.

## The learner chain

```mermaid
flowchart TD
    L[Learner] --> C[Course enrolment]
    C --> Lb[Lab assigned]
    Lb --> S[Lab session]
    S --> F[Completion + flag]
    F --> E[Evidence record]
    E --> R[Rubric review]
    R --> K[Competency with evidence]
    K --> D[Cyber DNA snapshot]
    D --> A[Career affinity]
    A --> G[Next step or pathway]

    E -.requires.-> Cn[Consent state]
    Cn -.revoked.-> X[No new evidence]
    S -.produces.-> An[Activity events]
    An --> An2[Aggregate analytics]

    subgraph Institution boundary
        L
        C
        Lb
        S
        F
        E
        R
        K
        D
        A
    end
```

Three properties hold at every stage:

- **The chain is auditable.** Completions, evidence, and reviews are
  append-only; the integrity ledger hashes critical rows so a change can be
  detected.
- **Consent gates the right-hand branch.** No consent, no DNA evidence; a revoked
  learner's replayed completion writes nothing.
- **Nothing crosses the institution boundary as rows.** Reports and OpenGRC
  receive aggregates and hashes.

## Domain ownership

A table belongs to exactly one domain; cross-domain reads go through a service.

| Domain | Owns | Why it is separate |
|---|---|---|
| Identity | Users, sessions, external identities | One place decides who someone is |
| Authorization | Roles, permissions, break-glass, impersonation | One policy engine, not SPA checks |
| Catalogue | Tracks, levels, labs | Content can change without touching delivery |
| Courses | Courses, enrolments, assignments, staff | Teaching scope is not platform scope |
| Sessions | Lab sessions, flag attempts, completions | Runtime state is disposable; records are not |
| Evidence | Evidence, reviews, appeals, contract reviews | The trust-sensitive core |
| Consent | Consent states, events, revocations, suppressions | Lifecycle, not a boolean |
| Cyber DNA | DNA evidence, snapshots, affinity | Separate bounded context with no foreign keys into labs |
| Analytics | Activity events, snapshots, readiness | Derived, suppressible, never authoritative |
| Security | Security events, audit, break-glass | Answers "who did what" |
| Integrity | Data integrity ledger | Proves the rest was not silently changed |

## Retention lifecycle

```mermaid
stateDiagram-v2
    [*] --> Active: evidence created
    Active --> Reviewed: rubric applied
    Reviewed --> Returned: more evidence needed
    Returned --> Reviewed: resubmitted
    Reviewed --> Archived: course closed
    Archived --> Expired: retention date reached
    Expired --> Disposed: retention job runs
    Active --> Suppressed: consent revoked
    Reviewed --> Suppressed: consent revoked
    Archived --> Suppressed: consent revoked
    Suppressed --> Disposed: purge
    Disposed --> Ledger: deletion recorded
    Ledger --> [*]
```

| State | What it means | Who can see it |
|---|---|---|
| Active | Evidence exists, not yet reviewed | Learner, reviewer |
| Reviewed | Rubric result recorded | Learner, course staff |
| Returned | Sent back with a reason | Learner, reviewer |
| Archived | Term closed; kept for records | Course staff, auditor |
| Expired | Retention date passed | Auditor only |
| Suppressed | Consent revoked; hidden and excluded from analytics | Privacy officer |
| Disposed | Purged by the retention job | Ledger entry only |

Suppression beats restore: a backup restored after a purge re-enters the
suppression ledger and stays hidden.

## The same architecture in four voices

| Engineer | Instructor | Institution | Learner |
|---|---|---|---|
| Append-only evidence records | Learner submissions cannot be silently altered | Audit trail for accreditation | My work is recorded as submitted |
| Integrity ledger | Grades can be trusted | Tamper-evident record for review | Nobody can quietly change my result |
| Consent lifecycle events | Learners can opt out of analytics | Privacy-by-design evidence | I control whether my data feeds guidance |
| DNA snapshots | Skill growth over a term | Programme-level outcome evidence | I can see how my skills grew |
| Cohort suppression | Small classes are not exposed | No misleading statistics | I am not a data point in a small group |

## OpenGRC export boundary

| Platform domain | Exportable as | Not exported |
|---|---|---|
| Evidence records | Objective evidence counts and hashes | Learner rows |
| Evidence reviews | Auditor-style review status | Reviewer identity |
| Competency reviews | Control validation summaries | Individual results |
| Security events | Security monitoring aggregates | Raw events |
| Consent events | Privacy compliance counts | Per-learner consent |
| Integrity ledger | Audit trail references | Ledger rows |

Payload shapes are in
[OpenGRC evidence integration examples](OPENGRC-EVIDENCE-EXAMPLES.md).

## Where the physical model lives

- `docs/DATA-DICTIONARY.md` — generated column list; CI fails when a model table
  is missing.
- `docs/DATA-CLASSIFICATION.md` — data classes and handling rules.
- `docs/PRIVACY-DATA-FLOW.md` — where data goes at runtime.
- `scripts/check-data-dictionary.py` and `scripts/check-tenant-isolation.py` —
  the gates that keep this page honest.
