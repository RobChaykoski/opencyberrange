# Release 5.65.42 deliverables

Date: 11 December 2026

A CI-truth patch: the scheduled UI smoke could report success while testing
nothing, and the software-integrity banner ran its label into the count.

## The UI smoke gate

The scheduled **UI smoke** workflow logs in as a dedicated student account,
loads the dashboard, profile, events, RangeBox, and the privacy settings, and
writes evidence. On 11 December the chromium job failed for an unrelated
reason (a 30 s connect timeout) and the other two engines reported success —
because `loginAs()` returned `null`, the script printed
`UI smoke skipped: set UI_SMOKE_TOKEN ...`, and exited 0.

The account was gone. `smoke_tester` was deleted from production on
16 November 2026 during test-account cleanup. The `UI_SMOKE_USERNAME` /
`UI_SMOKE_PASSWORD` secrets still held its credentials, so every scheduled run
since then was a skip. Production's own `security_events` confirmed it:
`auth.login_failed ... actor=smoke_tester account_exists=false`.

The script now distinguishes the two cases:

- nothing configured — skip, exit 0, as before;
- credentials configured and rejected — fail, exit 1, with a message that says
  what to rotate.

Verified locally against production: a rejected login exits 1 with the new
message; an unset login exits 0 with the skip message.

Two further stale pieces were removed with it:

- `UI_EXPECTED_VERSION` was pinned at `2.6.0` for a platform that reports
  `5.65.42`. A hand-maintained version pin in CI rots; the variable is deleted
  and the smoke keeps recording the observed version in `evidence.json`.
- `UI_PRIVACY_*` was never set, so the admin privacy-default checks have always
  been skipped. They stay skipped until an admin identity is configured; that
  is a separate decision because both production administrators are MFA-gated.

The live check is restored with a purpose-built `ci-smoke` student account on
production — no learner data, no courses, no completions — recorded here and in
the deployment statement.

## Software-integrity banner

The banner rendered `Verified223 of 223 labs checked...`. Vue condenses a
whitespace-only text node that spans a newline, and the banner had no gap of
its own. The gap is now a scoped rule (`margin-right` on the label) so a
formatter cannot reintroduce it.

## Verification

- `scripts/ui-smoke.mjs` exercised both branches against `https://ctfd.swocts.com`.
- Frontend build, lint, and unit tests pass.
- `supply_chain.py --update` and the two-pass integrity manifest regenerated;
  lock check passes over 936 files.

## Deployment

Frontend, CI, and one production account. No migration (Alembic stays at
`0081_webauthn`); no lab images.
