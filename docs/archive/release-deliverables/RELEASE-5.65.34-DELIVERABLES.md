# Release 5.65.34 deliverables

Date: 10 December 2026

A deploy correctness fix found while verifying 5.65.33: the development update
path rebuilt the workbook wiki with the *previous* release's builder image, so a
builder change could ship and appear to work while changing nothing.

## The defect

`scripts/deploy-updates.sh` (`seed_workbook`) ran
`docker compose --profile tools run --rm wiki-builder` without building the
image first. `compose run` reuses an existing image, and the development host
still had the wiki builder from 7 days earlier. The build printed "All wikis
built successfully" and the volume timestamp moved, so the only signal was the
generated HTML itself: zero `loading="lazy"` attributes after a release that
exists solely to add them.

Production was never affected: `scripts/deploy-inplace.sh` already runs
`--profile tools build wiki-builder` before the run, with a comment about
reusing a stale image.

## The fix

`seed_workbook` now builds the builder image (logging a warning and keeping the
last image only if the build itself fails) and then runs it, matching
production. The failure mode is unchanged in that a wiki build error is still a
warning rather than a failed deploy — the frontend still serves the previous
volume.

## Verification

- Development rebuilt with the current builder image: the builder logs
  `added image loading hints to 74 page(s)`, and the published HTML now has 75
  content images, 74 of them eager (the first on each page), 1 lazy, and none
  without an attribute. The full tree measurement, including the caveat about
  what the workbook actually contains, is in
  `docs/archive/release-deliverables/RELEASE-5.65.33-DELIVERABLES.md`.
- No test change: this is a shell path exercised by the deploy itself and
  confirmed by inspecting the published volume, which is the artifact that
  matters.

## Deployment

Deploy scripts only, plus the 5.65.33 builder change. No application code, no
migration (Alembic stays at `0081_webauthn`), no lab images.
