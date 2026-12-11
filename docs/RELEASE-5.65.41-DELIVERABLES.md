# Release 5.65.41 deliverables

Date: 11 December 2026

First slice of the `system` tab extraction: the software-integrity sub-tab is
now its own component, with its own state.

## What moved

`AdminSystemSoftwarePanel.vue` owns the software-integrity panel — the verify
button, the verified/mismatch banner, the build metadata list, and the issue
table — plus the three refs, two computeds, and the fetch that were previously
in `Admin.vue`:

- `softwareIntegrity`, `softwareIntegrityLoading`, `softwareIntegrityError`
- `integrityDigest`, `integrityIssues` (both read only this panel's data)
- `fetchSoftwareIntegrity`

The styles moved with the markup (`panel-header`, `section-title`,
`section-desc`, `empty-state`, `error-message`, `integrity-banner` and its
modifiers, `integrity-meta`, `integrity-table`), since a parent's scoped styles
do not reach a child.

## Behaviour

- The panel fetches when it mounts. The sub-tab is rendered with `v-if`, so
  opening System → Software runs the verification exactly as before; the parent
  no longer calls the fetch from the tab button.
- The endpoint, error text, and issue mapping are unchanged — including the
  `extra` and `unreadable` cases, which carry different wording from `missing`.

## Why a slice

The `system` tab is 921 template lines, 59 refs, 10 computeds, and about 15
fetch functions, with state shared across its six sub-tabs. Moving it in one
change would make the review a page of diff with no way to tell a real
regression from a moved line. The slices are: software (this release), data
integrity, backups, tester/stress/metrics, health.

## Verification

- Production build, lint, and 179 frontend tests pass; the UI-string budget is
  unchanged at 5937 (text moved file, not grew).
- Before/after screenshots of System → Software on development at 1440×1000, as
  an MFA administrator (see the deployment statement).

## Deployment

Frontend only. No migration; Alembic stays at `0081_webauthn`; no lab images.
