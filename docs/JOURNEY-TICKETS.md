# Journey tickets

A journey ticket is the shared work item for the learner journey. The first
type is **support**: the "Stuck? Ask for help" control files one, the operator
claims it, and the resolution is recorded. Later types (review, remediation,
follow-up) reuse the same ticket identity and lifecycle instead of creating a
new queue.

## The contract

| Field | Meaning |
|---|---|
| `ticket_key` | Readable identity, `SUP-000123` |
| `ticket_type` | `support` today; later types reuse the table |
| `title` | What the ticket is about |
| `priority` | `low`, `medium`, `high`, `critical` |
| `status` | `open` → `claimed` → `resolved` |
| `journey_stage` | `first-lab`, `exercise`, `assessment`, … |
| `user_id` | The learner |
| `lab_id`, `lab_slug`, `session_id` | Where they were |
| `step`, `message` | What they were doing and what happened |
| `contact_email` | How to reach them; defaults to the account email |
| `assigned_to` | The person who claimed it |
| `resolution_note`, `closed_at` | What fixed it |

Campaign tickets share the key/type/priority/status/assignment pattern but also
reserve capacity through `capacity_ledger`. Support tickets do not consume
capacity and do not write the ledger.

## The support sample

- The learner opens **Stuck? Ask for help** in the exercise workspace.
- The form asks where they are stuck, what happened, and an optional contact.
- Flags are **redacted** before storage: a pasted flag is replaced by a
  redaction token, and the form tells the learner not to paste one.
- The ticket is stored, the operator is emailed, and the learner sees
  `Support ticket SUP-000123 created. A person has been notified.`
- Admin → **Support** lists the queue. Claim before working it; resolve with a
  note. The queue is the durable record even when mail is not configured.
- A claim by a different administrator returns `409` and names the holder; the
  same administrator can re-claim. A resolved ticket cannot be claimed again.
  The resolution note is optional but recorded when present.

## API

| Method | Path | Who |
|---|---|---|
| `POST` | `/api/support/requests` | Learner |
| `GET` | `/api/support/requests/mine` | Learner |
| `GET` | `/api/admin/support/requests?status=open` | Admin |
| `POST` | `/api/admin/support/requests/{id}/claim` | Admin (`409` if another admin holds it) |
| `POST` | `/api/admin/support/requests/{id}/resolve` | Admin |

## Why not lab issues

A lab issue is content triage: the workbook step is wrong, a screenshot is
stale, a command fails for everyone. A journey ticket is learner support: this
person is stuck now. They have different owners and different states, and
conflating them hides the support load inside the content backlog.

## Measuring it

`scripts/pilot-metrics.py` reports support tickets alongside the Pilot 2 funnel:
new accounts, launches, first attempts, completions, fifteen-minute
completions, return, surveys, and issues. The gate itself is tallied from
`docs/human-verification.yaml`.
