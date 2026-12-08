# Release 5.65.14 deliverables

Date: 8 December 2026

A maintenance patch. It clears the five open dependency advisories, brings the
dependency set up to what the declared ranges already allow, fixes the restore
drill so it stops failing on append-only tables, and records why the Dependabot
pull requests had been unable to merge.

## Dependencies

### Advisories cleared

GitHub reported five alerts on the default branch, all in the frontend
lockfile: `cross-spawn` 7.0.6 (critical, plus two high) and `minimatch` 11.0.1
(high and medium). They are dev-toolchain packages, which is why the blocking
`npm audit --omit=dev` gate stayed green while the alerts accumulated.

- `cross-spawn` moved to 7.1.2.
- The `minimatch` override was pinned at 11.0.1 and is now `^11.0.10`, the first
  release past both advisories. A plain `npm audit fix` cannot reach it because
  the parent toolchain would need a breaking bump.

`npm audit` reports 0 vulnerabilities.

### Currency pass

- Backend: PyYAML 6.0.4, PyOTP 2.12.3, pymdown-extensions 13.1.2, pytest-cov
  7.1.0.
- CI: `actions/setup-node` 7.2.0, still digest-pinned.
- Frontend: `npm update` within the declared ranges (vite 8.4.1, vue-router
  5.6.1, eslint 10.16 and siblings). Lint reports 0 errors, 133 tests pass, and
  the production build succeeds.

Held back deliberately: `httpx` 0.29 (Starlette's `TestClient` is built on it),
`vitest` 5, `jsdom` 31, and `actions/upload-artifact` 7. These are majors and
need their own verification pass.

### Why Dependabot could not merge

Every open Dependabot pull request failed the same gate: it changed a covered
file without refreshing the signed `supply-chain.lock.json`, and Dependabot
cannot run `supply_chain.py --update` or sign the result. None of the upgrades
were broken. The fix was to take them in batches with the lock regenerated
once, which is what this release does. The structural friction remains a
decision for the next maintenance pass.

## Operations

### Restore drill and append-only tables

The weekly drill compared every table with exact equality. `activity_events`
grows continuously, so a backup taken before the drill always held fewer rows
than the live table and the drill reported a false failure.

Append-only tables now pass when the restore holds fewer rows than live, and
still fail when it holds more, because that would mean rows vanished from
production. Counts that are not numeric fail as unreadable instead of being
compared as strings. The comparison is driven by a stub `docker` in the test
suite, so the logic is exercised rather than asserted on.

## Verification

- Backend: 1587 passed, 4 skipped.
- Frontend: 133 passed; lint 0 errors; production build succeeds.
- `npm audit`: 0 vulnerabilities.
- Signed supply-chain lock covers 906 files and 223 lab hashes.
- OpenAPI export, API manual, content-alignment, documentation map, and
  publication audit pass.

## Deployment

No migrations. Alembic stays at `0080_beginning_level_names`. The frontend
image is rebuilt because its dependency tree changed; the backend image is
rebuilt for its requirement bumps.
