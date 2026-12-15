# Release 5.65.8 deliverables

Date: 5 December 2026

A desktop-friction release, plus the release-gate fix that let it ship.

## RangeBox: the Firefox sandbox bar is gone

Every RangeBox window carried a permanent bar:

> The security sandbox is disabled. Your configuration is unsupported and less
> secure.

It is accurate. The image sets `MOZ_DISABLE_CONTENT_SANDBOX=1` because Docker's
default seccomp profile blocks `clone(CLONE_NEWUSER)`, and granting user
namespaces to a container where the learner is already root widens the kernel
attack surface without protecting anything the browser can reach. The container
is the boundary.

The bar was not dismissible, so it sat above every lab. The image now seeds a
Firefox profile at build time and ships:

- `RangeBox/firefox/user.js` — enables profile stylesheets, turns off the
  default-browser prompt and browser telemetry, and records the namespace pref.
- `RangeBox/firefox/chrome/userChrome.css` — hides the
  `sandbox-content-disabled` and `sandbox-unprivileged-namespaces` infobars.

The profile database is generated once during the build so the install hash is
correct on every host; Firefox runs as `kali` for that step because it refuses to
start as root when `$HOME` belongs to another user.

Verified by A/B on development: with the stylesheet removed the bar appears;
with it, a clean window. The security model page records the trade-off, and
`docs/WHY-RANGEBOX.md` answers "is the browser sandboxed?" honestly.

## Deploy guard: stale lab networks no longer block a release

`deploy-inplace.sh` counted every Docker network named `lab_*`. Error and
expired sessions left six of them behind on production with no container
attached, so `v5.65.7` was refused with "Active lab sessions detected" while
nobody was using the platform.

The guard now counts a lab network only when it still has a running container.
Two file-level tests cover the guard and the Firefox seed.

## Documentation

- [Catalogue coverage against critical infrastructure](../../CATALOGUE-COVERAGE.md) —
  the 223 labs by track, the ten sectors, NIST CSF 2.0 functions, the honest
  gaps, and twelve labs that would close the most important ones.
- [Release 5.65.7 deliverables](RELEASE-5.65.7-DELIVERABLES.md) — the wiki
  sanitizer and frontend hardening shipped in this release's predecessor.

## Tests

- 2 new tests: Firefox profile seed, deploy guard.
- Full backend suite on CI.
- Frontend build unchanged.

## Supersedes

`v5.65.7` (tagged, not deployed). The wiki-builder rebuild and Markdown
sanitizer ship with this release.

## Deployment

Deployed to production on 5 December 2026: `/api/version` reports `5.65.8`,
`/health` is green on PostgreSQL 17.12, the wiki build sanitized 389 Markdown
sources, and both `opencyberrange/rangebox:lite` and `:full` were rebuilt on the
host. Rollback images are `pre-v5.65.8`, alongside the release backup.

The wiki-builder image is rebuilt before the wiki volume, so the sanitizer is
active; the RangeBox image is rebuilt separately because the platform deploy does
not own it.
