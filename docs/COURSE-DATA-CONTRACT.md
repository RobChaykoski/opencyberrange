# Course data contract and consent

Status: **design, Release 6.5**. This is **per course**: each course publishes
its own contract, and a learner consents to that course's contract. A learner's
mode can differ from one course to the next.

## Scope

- One **course data contract** per course, versioned and immutable once learners
  have consented. A material change creates a new version and requires
  re-consent; it cannot be applied retroactively.
- One **learner consent** per learner, per course, per contract version.
- One **research request** per study, approved by the institution for each course
  it draws from and accepted by each learner whose data it would include.

Nothing here is platform-wide by default. The platform provides the mechanism;
the course supplies the policy.

## Modes

| Mode | Learner gets | Institution keeps | Optional uses |
|---|---|---|---|
| **A - Standard institutional** | Grading, feedback, credential, portfolio | Accepted artifacts and decisions per retention matrix | Portfolio publication; no research without a per-request approval |
| **B - Learner-controlled** | Grading and feedback; portfolio owned by the learner | Minimum needed to grade and defend the grade; accepted artifacts only, not raw activity | None by default |
| **C - Opt-out of the course contract** | No institutional record beyond a legal-minimum enrollment record; learner manages their own evidence | Legal minimum only | None |

## Course contract

```yaml
course_data_contract:
  course_id: PILOT-EVID-01
  version: 1.0.0
  published_at: 2026-11-29
  supported_modes: [A, B]
  default_mode: A
  required_processing:
    - grading
    - platform_security
    - legal_obligation
  optional_processing:
    - portfolio_publication
    - organizational_memory
  unsupported_mode_consequences:
    C: >-
      This course cannot grade or credential a learner who opts out of the
      institutional record, because assessment evidence would not be retained
      or verifiable. Ungraded attendance may be approved by the instructor.
  retention_summary: >-
    Accepted artifacts follow the Release 6.5 matrix; optional uses end when the
    learner withdraws them.
```

The course publishes this **before enrolment**. The organization may opt out of
supporting a mode. It may not pretend to support it and degrade the learner
quietly.

## Consent

```yaml
learner_consent:
  learner: internal-reference
  course_id: PILOT-EVID-01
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
  consent to a mode the course cannot deliver.
- **No silent downgrade.** If a learner selects an unsupported mode, the course
  says so at enrolment and offers the supported alternatives.
- **Prospective change.** A learner can move to a stricter mode at any time.
  Future collection and optional uses stop; prior grading records remain unless
  policy or law allows deletion.
- **Per-course independence.** Choosing Mode B in one course does not change the
  learner's mode in another course.
- **Artifacts carry purpose.** Each artifact records the purpose it was collected
  for and the course mode in force. Access checks test both, not just role.
- **Portfolio is always exportable.** Even in Mode A, the learner can export
  their own signed portfolio without institutional-only fields.
- **Withdrawal is recorded.** Revoking an optional purpose writes an event, and
  retention jobs exclude artifacts whose only purpose was revoked.
- **Research is per request, never a standing consent.** See below.

## Research requests

There is no blanket research permission. Every study is a separate request that
the institution approves **for each course it draws from**, and every learner
whose data would be included accepts individually.

```yaml
research_request:
  id: RR-2027-03
  title: Does evidence-first feedback improve transfer?
  investigator:
    name: internal-reference
    institution: example.edu
  courses:
    - PILOT-EVID-01
    - LINUX-FOUNDATIONS-01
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
  access_model: clean_room
  clean_room:
    environment: Approved analysis enclave; data never leaves it
    allowed_operations:
      - aggregate_query
      - statistical_analysis
      - model_training
    output_controls:
      minimum_cell_size: 10
      forbid_row_level: true
      forbid_free_text: true
      reviewer: ethics_office
      release: after_review
    audit: Every query, output, and release is logged
  publication: Aggregate results only; no learner-level quotes without a second approval
  withdrawal: Stop future use; prior aggregate results cannot be retracted
  access:
    - investigator
    - ethics_office
  approvals:
    institution:
      - course_id: PILOT-EVID-01
        status: pending
        reviewer: internal-reference
        decided_at: null
      - course_id: LINUX-FOUNDATIONS-01
        status: pending
        reviewer: internal-reference
        decided_at: null
    learners:
      - learner: internal-reference
        course_id: PILOT-EVID-01
        status: pending
        decided_at: null
        guardian_required: false
```

Rules:

- **Both approvals are required** for the course. Institution approval is not a
  substitute for learner approval, and a learner opt-in cannot override the
  institution's refusal.
- **Every course approves separately.** A request covering two courses needs an
  approval for each; one course's approval does not cover the other.
- **The request is the schema.** Only the fields in `data_fields` are copied;
  `excluded_fields` are enforced by the export job.
- **Full details to both sides.** The institution and the learner see the same
  purpose, fields, retention, storage, publication plan, risks, and withdrawal
  terms before deciding.
- **Minors and guardians.** Guardian approval is required in addition to the
  learner's assent and the institution's approval.
- **No production access.** The research store is separate.
- **The clean room is the default access model.** Investigators do not receive a
  row-level extract. They run approved operations inside the enclave, and only
  reviewed outputs leave it.
- **Expiry is automatic**, with an audit event.
- **Publication is limited to what was approved.**
- **Declining has no academic consequence** and is not visible to the instructor
  as a performance signal.

### Data clean rooms

The research dataset is not a file that is handed over. It is a controlled
environment with an approved analysis surface.

| Control | Rule |
|---|---|
| Access | Named investigators only, per approved request |
| Compute | Approved operations inside the enclave; no raw export |
| Output | Reviewed before release; minimum cell size; no free text |
| Row-level data | Forbidden by default; a separate, higher-tier approval is required to change that |
| Re-identification | Tested against the request's excluded fields and cohort sizes |
| Audit | Every query, output, and release is logged |
| Expiry | Enclave and dataset destroyed at the stated retention |
| Linkage | No joins to production data or external datasets without a new approval |

A request may choose a lower-assurance model (a de-identified extract) only by
declaring it explicitly and obtaining a separate approval from the institution
and every learner. The default is the clean room.


## Data model sketch

| Record | Key | Notes |
|---|---|---|
| `course_data_contracts` | course_id, version | Immutable after publication |
| `learner_consents` | learner_id, course_id, contract_version | One active per course |
| `consent_events` | id, consent_id, purpose, action, at | Append-only |
| `research_requests` | id, version | No dataset until approvals |
| `research_approvals` | request_id, course_id, actor, decision | Institutional and learner rows |
| `research_datasets` | request_id | Separate store; expires |
| `clean_room_sessions` | id, request_id, investigator | Enclave access, logged |
| `research_outputs` | id, session_id, status | Reviewed before release |
| Artifact purpose | artifact_id, purpose, course_id, mode | Enforced on query/export |

## Definition of done

- A course cannot publish a contract without supported modes, required
  processing, and consequences for unsupported modes.
- Learner consent is versioned and bound to one course and one contract version.
- Changing the contract after consent creates a new version and requires
  re-consent.
- Every evidence query and export checks role, course, mode, and purpose.
- A learner can move to a stricter mode per course without affecting other
  courses.
- No research dataset exists without an institutional approval for **each**
  course and an approval from **each** learner in it.
- The export copies only the request's `data_fields`; excluded fields are
  rejected by test.
- Research defaults to a clean room; a row-level extract is refused unless a
  separate approval names it.
- Every clean-room query and output is logged, and an output is released only
  after review.
- The dataset and enclave are destroyed at the stated retention, with an audit
  event.
- Declining research or choosing Mode B/C has no effect on grading.
