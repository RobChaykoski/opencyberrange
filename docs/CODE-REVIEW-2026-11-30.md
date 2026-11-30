# Code review — Pilot 2 (5.63.2–5.63.9)

Date: 2026-11-30
Scope: `v5.63.1..HEAD` (flag rotation, quiz ordering, question bank, lab tool
metadata, journey tickets, metrics, deploy/prebuild).
Method: diff review of the new modules, authorization and tenant path tracing,
migration review, the full test suites, CI (CodeQL, Trivy, quality, frontend,
backend), and the operational checks used during the pilot.

## Verdict

No P0 or P1 defects found in the reviewed paths. The learner-facing risks that
started this work are closed: a correct flag is no longer refused, quiz options
are shuffled and remapped, the workbook renders, and the support path is
authenticated and rate-limited.

The findings below are P2/P3. None of them should delay the first fresh-eyes
run.

## Verified controls

- Support endpoints: learner create/list are authenticated; the queue, claim,
  and resolve require an admin; the queue, claim, and resolve filter by
  institution.
- Question bank answers are admin-only; review state is keyed by content hash
  and a stale review is refused.
- Flags are redacted before a support ticket is stored; the regex is bounded
  (CodeQL finding fixed).
- Flag rotation fails safe: an unsound lab grades the static value, and the
  audit blocks new unsound labs.
- Quiz options are shuffled per attempt/learner, and the authored index is
  recovered before grading; level and exercise paths both covered.
- Migrations `0076–0078` are idempotent, indexed, and have downgrades; the
  Alembic baseline is `0078_journey_tickets`.
- The metrics sampler ends its transaction before Docker; expired-session
  cleanup no longer holds row locks across teardown; an idle-in-transaction
  timeout is set.
- CI: backend 819, frontend 119, CodeQL, Trivy, docs, compose, and quality gate
  all pass.

## Findings

### P2 — fix before scaling past the first cohort

1. **Support claim can be overwritten.**
   *Resolved in 5.63.10:* a claim by a different admin returns `409`; the
   holder can re-claim. Two admins (or two tabs) can no longer both believe they
   own the ticket.
   `journey_tickets.claim()` sets `status="claimed"` and `assigned_to` without
   checking the current holder. Two admins (or two tabs) can both believe they
   own the ticket; the last write wins. The pilot has one operator, so it is not
   urgent, but the contract should reject a claim by someone other than the
   current assignee.
   *Fix:* return `409` when the ticket is already claimed by a different admin;
   allow the same admin to re-claim. Add a test.

2. **`journey_tickets` has service-level tenant filtering only.**
   The table is not in `TENANT_TABLES`, so there is no RLS backstop. Every
   current query filters by `institution_id`, and `mine()` filters by user, so
   there is no exposure today; the risk is a future query that forgets the
   filter. `lab_issues` has the same exemption.
   *Fix:* either add it to `TENANT_TABLES` with the owner derivation, or record
   the exemption beside `lab_issues` in the tenant-isolation status.

3. **Tool metadata needs a sync on upgrade, not just install.**
   *Resolved in 5.63.10:* `app.scripts.sync_lab_tools` updates only `labs.tools`,
   and `deploy-inplace.sh` runs it after the backend is healthy.
   `lab_tools` is merged by `discover_labs`, which runs during install and when
   an admin syncs. A platform upgrade does not run it, so the 83 backfilled labs
   show tools in the audit but not in the learner UI until a sync. We ran the
   sync manually for 5.63.8/5.63.9; a future release that edits the central file
   needs the same step.
   *Fix:* add a lightweight `sync-lab-tools` step to `deploy-inplace.sh` (or a
   startup check that updates only `labs.tools`). A full `discover_labs` is
   heavier than needed.

4. **A support ticket can name any lab and session.**
   `create_support()` looks up the slug and stores the supplied `session_id`
   without checking visibility or ownership. The message is the learner's own,
   and rate limiting applies, so the impact is noise rather than disclosure.
   *Fix:* resolve the lab through the visible-lab helper and derive the session
   from the user's active session, or accept the current behaviour explicitly
   so a locked-out learner can still ask for access help.

5. **The deploy prebuild lock only guards deploy-started builds.**
   *Resolved in 5.63.10:* the lock moved into `prebuild-labs.sh`; manual and
   deploy-started builds now share it.
   `deploy-inplace.sh` uses `flock -n` for its background `--changed` build, but
   a manual `prebuild-labs.sh --all` does not take the same lock. We avoided the
   overlap with `--skip-labs`; a future operator may not.
   *Fix:* take the lock in `prebuild-labs.sh` itself, or have the deploy detect a
   running prebuild.

### P3 — backlog

1. Certification quiz results use the raw question id as `result.id`, while the
   served `id` is the certification key. It is only a Vue key today; use the
   served key for consistency.
2. `StuckHelp` copies the `step` prop once; switching workspace tabs does not
   update the prefilled step.
3. `pilot-metrics.py` counts every student account created in the window,
   including seeded/test accounts. Filter or annotate before quoting it as a
   participant count.
4. The host `127.0.0.1:8000` mapping is stale; nginx and the container health
   check work. Refresh at the next maintenance window.

## What this review does not cover

- Content QA across 223 labs and the 69 labs still without tool metadata.
- A full penetration test or threat model of the Docker/lab boundary.
- Load testing at 20 concurrent learners (the Pilot 2 environment test).
- The competency-contract re-attestations and the pending signatures.

## Recommendation

Run the first fresh-eyes participant now. Fix P2-1 and P2-3 before the cohort
grows; schedule P2-2/P2-4/P2-5 with the next maintenance patch. Keep P3 in the
backlog until the gate is answered.
