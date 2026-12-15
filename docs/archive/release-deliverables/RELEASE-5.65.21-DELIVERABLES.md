# Release 5.65.21 deliverables

Date: 10 December 2026

A learner-experience patch. It shortens the student dashboard and fixes the one
serious accessibility issue found by the first axe scan.

## Student dashboard

The dashboard stacked about a dozen equal-weight sections, so the next action
was buried and mobile became a very long scroll. Three heavy sections are now
collapsed behind `<details>` summaries, which keep their content and keyboard
behaviour:

- **Learning analytics** — growth, reliability, and the competency radar.
- **Surveys** — optional feedback.
- **Exercise completion matrix** — per course and level.

The hero, Cyber DNA band, VPN and milestone strip, trophy case, track progress,
and recent victories stay visible. Nothing is removed; opening a section shows
exactly what was there before.

## Accessibility

- The sidebar's Journey link announced "Journey and mission" while its visible
  text is "Journey & mission". The explicit label is gone, so the visible text is
  the accessible name.

## Verification

- **axe-core** at 375, 768, and 1280 on dashboard, discover, profile, and
  RangeBox: 0 violations at the two smaller widths; the single serious finding
  at 1280 was the sidebar label above and is fixed.
- Frontend: 136 passed; the production build succeeds.
- Signed supply-chain lock covers 915 files and 223 lab hashes.
- Content-alignment, documentation map, publication audit, OpenAPI export, and
  release-proof gates pass.

## Deployment

No migration. Alembic stays at `0081_webauthn`. Both images are rebuilt for the
version bump; no lab images change.
