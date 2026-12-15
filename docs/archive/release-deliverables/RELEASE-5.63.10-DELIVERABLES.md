# Release 5.63.10 deliverables

Date: 2026-11-30

The Pilot 2 patch line from 5.63.1 through 5.63.10: assessment safety, the
learner help path, lab tool metadata, and the transaction fixes found in
production.

## Learner-facing

- **Stuck? Ask for help** creates a support journey ticket (`SUP-000123`) from
  inside a running exercise, with the learner, lab, journey stage, step, and
  message. Pasted flags are redacted. The lab keeps running.
- **Workbook** renders inside the workspace with `allow-same-origin`; the unsafe
  paste dialog is suppressed so a copied command reaches the terminal.
- **Per-session flags** are verified end to end, including topology labs; a
  correct flag is never refused because of rotation.
- **Answer options are shuffled** per attempt for exercise knowledge checks,
  level quizzes, and the threat-map quiz; grading recovers the authored index.
- **Tool requirements** appear on lab rows so learners can match an exercise to
  the tools they have.

## Administration

- **Admin → Platform settings → Support**: claim and resolve learner help
  tickets. A claim held by another administrator returns `409`; the holder can
  re-claim.
- **Question bank** with human review: answers are admin-only, review state is
  keyed by content hash, and a stale review is refused.
- **Lab tool metadata** is backfilled for 154 of 223 labs in
  `platform/backend/app/data/lab-tools.yaml`, with a CI ratchet and
  `docs/LAB-TOOL-AUDIT.md`.
- **Deploy-time tool sync**: `app.scripts.sync_lab_tools` refreshes only
  `labs.tools`, so a central change reaches the UI without a full discovery run.
- **Prebuild lock** moved into `prebuild-labs.sh`; manual and deploy-started
  builds cannot race the same image tags.

## Reliability

- Integrity-trigger DDL no longer deadlocks against an idle-in-transaction
  session; the sampler commits before Docker, and expired-session cleanup does
  not hold row locks across teardown. `idle_in_transaction_session_timeout` is a
  backstop.
- Deploy refreshes changed lab images in the background and records the log at
  `/tmp/ocr-lab-prebuild.log`.

## Evidence and review

- `scripts/pilot-metrics.py` prints the Pilot 2 funnel and the fresh-eyes gate.
- [Code review, 30 November 2026](../../CODE-REVIEW-2026-11-30.md): no P0/P1; P2 claim
  conflict, tool sync, and prebuild lock fixed here.
- [Services audit, 30 November 2026](../../SERVICES-AUDIT-2026-11-30.md): services
  healthy; the NAS export is read-only, and the weekly restore drill compares
  append-only counts incorrectly.

## Verification

- Backend suite 819 passed (637 skipped without a database); frontend 119 passed.
- Migrations `0076`–`0078` applied; Alembic head `0078_journey_tickets`.
- Supply-chain lock signed and verified; integrity manifest regenerated twice.
- Production and development report `5.63.10`; support endpoints return `401`
  unauthenticated; the deploy tool sync is idempotent (`updated 0 lab(s)`).
