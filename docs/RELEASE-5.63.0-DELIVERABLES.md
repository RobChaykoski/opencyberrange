# Release 5.63.0 deliverables

Date: 2026-11-29

The 6.5 and 7.x slices merged since 5.62.0, plus the Pilot 2 readiness work.

## Runtime

- Campaign instances, artifacts, persistent state, questions, and events
  (`0073`).
- Ticket board, capacity ledger, WIP cap, competency gates (`0074`).
- Research requests and the local clean room with opt-in external sharing
  (`0075`).
- Purpose-scoped evidence export; the payload states `signed: false` until an
  instructor GPG signature is verified.
- Contract signature guard: a submitted competency set must match the server's
  contract.
- Workbook same-origin under `/wiki/`; no advertised `:8443` origin.

## Journey and curriculum

- All 19 Linux campaign labs connected; `defend` stage ends in a remediation
  plan.
- `linux-4-3` and `linux-4-1` topology enforced and verified on development
  (5/5 and 4/4 checks; student bridge blocked). Exposure labs corrected.
- Journey metadata excluded from the signed `lab_hash`; 19 contracts unaffected.

## Pilot 2 readiness

- Beginner orientation: sign-in facts, dashboard first-exercise action, launch
  help, guide coverage, and a CI gate.
- First-15-minutes plan, checklist, and operational plan (support, severity,
  recovery, golden path, day-2, privacy, instructor kit, known issues,
  fresh-eyes test).
- Survey templates (quick pulse, full assessment, onboarding, inclusive
  experience) and consent statements with autofill variables.
- Recognition for help-seeking and confirmed bug reports (design).
- Standards: language, professional scenarios, discovery and play, graduation,
  transcripts, polish, inclusivity, adaptive vocabulary.

## Verification

- Backend suite and frontend suite green in CI at the release commit.
- Supply-chain lock signed and verified; integrity manifest regenerated twice.
- Dev and prod pre-release database backups taken and gzip-tested.

## Deployments

- Development: see `PRODUCTION-DEPLOYMENT-STATEMENT.md`.
- Production: same, with `pre-v5.63.0` rollback images.
