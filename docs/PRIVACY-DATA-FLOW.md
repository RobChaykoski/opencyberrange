# Privacy and data flow

What the platform records, where it goes, and what never leaves the host. This is
an operational explanation; the legal texts are
[Privacy notice](PRIVACY-NOTICE.md),
[Privacy and data deletion](PRIVACY-AND-DATA-DELETION.md), and
[Data classification](DATA-CLASSIFICATION.md) and the
[conceptual data model](CONCEPTUAL-DATA-MODEL.md).

## Principles

1. **Self-hosted by default.** Learner records stay on the institution's host.
2. **Aggregate across boundaries.** OpenGRC, reports, and federation receive
   counts, stable identifiers, and hashes — never learner rows.
3. **Consent gates analytics.** Revoking consent stops collection; replaying a
   completion afterwards writes no evidence.
4. **Minors are excluded from analytics by default.** Course gradebook exports
   are the documented exception, and they are instructor-only and audited.
5. **Deletion is a transaction.** Erasure purges the learner's DNA evidence and
   snapshots; educational records follow the retention policy.

## Data map

| Data | Lives in | Who sees it | Retention |
|---|---|---|---|
| Account, role, institution | `users` | Administrators, the learner | Life of the account |
| Course enrolment | `course_enrollments` | Course staff | Course plus retention policy |
| Lab completion and attempts | `lab_completions`, `activity_events` | Learner, course staff | Aggregate after term; raw rows per policy |
| Flags and submissions | `lab_submissions` | Learner, course staff | Course duration |
| Evidence and reviews | evidence records, rubrics | Learner, reviewer | Course plus retention policy |
| Cyber DNA evidence | `dna_evidence_records` | Learner only, consent-gated | Until revoke or erase |
| Session and support tickets | `journey_tickets` | Learner, assigned staff | Closed plus policy |
| Security events | `security_events` | Administrators, auditors | Audit retention |
| Backups | host volume, off-host copy | Operators | 14 days local; off-host per policy |

## Flow

```text
Browser ──TLS──> nginx ──> backend ──> PostgreSQL
                   │          │
                   │          ├─> workbook (same-origin, authenticated)
                   │          └─> lab containers (per-learner network)
                   │
                   └─> wiki (auth_request; no public mirror)

Backend ──aggregate counts + hashes──> OpenGRC / reports
Backend ──nothing about a learner────> external services
```

- The browser never receives another learner's rows.
- The wiki is authenticated per path; it is not mirrored to a public host.
- Lab traffic is isolated; the platform does not proxy learner payloads.
- Outbound email, when configured, carries the message only, not the record.

## Analytics and suppression

- Cohorts below the configured minimum are suppressed, not shown as zero.
- A competency with no evidence is **unmeasured**, never scored as weak.
- Instructors see course-scoped data; platform administrators see aggregate
  operations data; there is no employer or public view.

## Consent and erasure

| Action | Effect |
|---|---|
| Consent revoked | DNA endpoints return `403`; new completions write no evidence |
| Erasure requested | DNA evidence and snapshots purged transactionally; educational records follow policy |
| Account deleted | Sessions revoked; rows removed or anonymised per retention rules |
| Backup restored | Restored data re-enters the same consent and retention rules |

## What never leaves the host

- Learner names, emails, IDs, submissions, and evidence files.
- Raw flags and answer keys.
- Packet captures and payloads.
- Per-learner rows in any report, OpenGRC bundle, or AI prompt.

## OpenGRC boundary

OpenGRC is the governance system of record. It receives **aggregate evidence**
with stable identifiers and hashes, a period, and a control or framework
reference. It does not receive learner rows. See
[OpenGRC evidence integration examples](OPENGRC-EVIDENCE-EXAMPLES.md).

## Operator obligations

- Encrypt the host volume; backups contain the platform `.env` and the Fernet key.
- Keep the off-host backup encrypted and test a restore on a schedule.
- Rotate release and encryption keys separately; the release key is signing-only.
- Review access to the admin role; it can export and impersonate, and both are
  audited.
