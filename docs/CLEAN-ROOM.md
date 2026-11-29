# Clean room (Release 6.6)

Status: **local runtime implemented; external enclave sharing implemented behind
configuration; container isolation deferred.**

## What it is

A clean room is a request-scoped dataset an approved research request may read.
It is not a copy of the warehouse and it is not a dashboard: the request names
its fields, the institution approves it per course, each learner approves
themselves, and the dataset is built from those fields only.

## Local (default)

`POST /api/research/requests/{id}/cleanroom` builds the dataset and writes it to
a private file under `CLEANROOM_ROOT` (default: the system temp directory) with
mode `0600`. The response reports:

- the fields that were copied;
- `unavailable_fields` — names in the request that the platform does not copy,
  so a typo is visible rather than silently empty;
- `excluded_learners` — learners without an approval, whose rows are omitted;
- `expires_at` — `CLEANROOM_TTL_HOURS` (default 24) after opening.

Reading the status after expiry closes the session and deletes the file.
`POST .../cleanroom/close` deletes it immediately.

Only these fields can be copied: `learner_id`, `course_id`, `source_type`,
`source_id`, `rubric_id`, `rubric_version`, `confidence`, `status`,
`collected_at`, `artifact_sha256`, `competency_ids`. Raw answer text and reviewer
notes are not in the set.

## External sharing (opt-in)

Sharing is a separate action, never automatic:

```bash
CLEANROOM_EXTERNAL_URL=https://enclave.example/ingest
CLEANROOM_EXTERNAL_SECRET=<32+ characters shared with the enclave>
```

`POST .../cleanroom/share` sends the same projected dataset as JSON with
`X-OCR-Signature: HMAC-SHA256(secret, body)` and `X-OCR-Request`. The response
status is recorded as the receipt. A missing configuration is reported
(`cleanroom_external_not_configured`), never treated as a successful share.

The platform does not broaden the dataset to share it, and does not keep a copy
at the enclave: it records that it sent one and where.

## Approvals

- The institution approves the request per course
  (`POST /api/research/requests/{id}/approvals` as course staff).
- Each learner approves themselves through the same endpoint.
- The request becomes `approved` when every named course has institutional
  approval.
- Opening a clean room refuses a course without institutional approval and
  omits learners without their own.

## Deferred to 6.6.1

- Container/network isolation for the local clean room (separate service, no
  persistent mount). Today it is a private file and a request-scoped record.
- A learner-facing approval screen; approvals are API-only so far.
