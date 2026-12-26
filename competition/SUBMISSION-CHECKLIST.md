# Submission checklist

Status legend: `[x]` verified in the repository or release evidence,
`[ ]` action still required for a specific competition, `[~]` partially done.

## Release and reproducibility

- [x] Signed release baseline `v5.65.90` (`5ed8536a`) exists.
- [x] Signed supply-chain lock and runtime integrity manifest verified by
  release preflight.
- [x] Release notes, changelog, deployment record, and rollback images recorded.
- [ ] Select the exact submission commit/tag required by the event and confirm
  the competition package files at that tag (this package is on `main` after
  `v5.65.90`; cut a release candidate if the event requires one revision).
- [ ] Confirm the event accepts a submission based on a prior upstream project
  rather than a from-scratch original project.
- [ ] Confirm the event's licence, redistribution, commercial-use, and
  derivative-work rules against PolyForm Noncommercial 1.0.0.
- [ ] Confirm the event's AI-assistance disclosure rules and attach the
  disclosure in [LICENSE-AND-ATTRIBUTION.md](LICENSE-AND-ATTRIBUTION.md).

## Demonstration environment

- [ ] Provision a synthetic demo instance (never production credentials or
  private keys) and verify `/api/version` returns the baseline release.
- [ ] Verify the seven public demonstration labs in
  [README.md](README.md) launch and complete in the demo environment.
- [ ] Record a backup walkthrough video in case live connectivity fails.
- [ ] Prepare a reset/shutdown procedure for the demo host.

## Evidence package

- [x] Architecture, security, privacy, accessibility, testing, known-limitation,
  and licence pages exist in this directory and link to authoritative sources.
- [x] Learning-outcomes evidence matrix for seven demonstration labs exists.
- [ ] Attach or refresh a screen recording and 2–3 high-quality screenshots of
  the learner and instructor experience.
- [ ] Record the latest CI/security-scan results for the exact submission
  commit in the submission bundle.
- [ ] Confirm no secrets, real learner data, internal hostnames, or keys are in
  the bundle (`python scripts/audit-publication.py --summary`).

## Review and honesty gates

- [x] Unverified and deferred claims are listed in
  [KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md).
- [ ] Independent reviewer pass: one educator, one software/security reviewer,
  and one student unfamiliar with the platform.
- [ ] Confirm event-specific eligibility, category, team members, and
  contributor acknowledgements before submitting.
