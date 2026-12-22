# Release safety and operations recommendations — 22 December 2026

Status: **recommendations recorded, not implemented.** Check each item against
the current tree before acting; the signed tag and `versions.yaml` win. The
reviewer's top two priorities are the **generated route-protection test** and
the **Alembic migration move**; the rest are sequenced below them.

## Deployments

- **Make the deploy repeatable and reversible.** The repository already records
  deployments, pins images by digest, and signs a supply-chain lock file. Keep
  that, and add a one-command rollback to the previous release. Test rollback on
  staging, including the database; a rollback that cannot undo a schema change
  is not a rollback.
- **Run migrations as a separate step.** `main.py` currently runs inline
  `ALTER TABLE` statements at every start, in every worker. Move them to
  Alembic and run migrations once, before the new version starts. Use
  expand-then-contract changes (add a column, deploy, backfill, then remove the
  old one) so old and new versions can run side by side.
- **Health checks that mean something.** Add readiness (database, Redis, and
  Docker proxy reachable) separate from liveness, and have the proxy stop
  routing to an unready instance.
- **Deploy outside event windows.** Keep a calendar of events and exams, block
  deploys during them, and drain labs before restarting (stop new launches, let
  running sessions finish). Show a maintenance banner using the
  `lab.maintenance` message.
- **Staging that matches production.** Same images, same Compose file, same
  proxy and firewall rules, with fake data. Run the isolation scripts and the
  nightly UI smoke test there first. Include a production-like data volume so
  slow queries show up before students find them.
- **Check configuration at startup.** The app already rejects weak secrets.
  Extend it to refuse to start when required settings are missing or still at
  defaults (`change-me` values), when `RATELIMIT_STORAGE_URI` is `memory://`
  with more than one worker, or when `SETUP_TOKEN` is still set after setup.
- **Backups and restore.** Practise the restore on a clean machine each
  quarter, time it, and record the result. Back up the settings and
  secrets-handling state too, and keep one copy off the host.
- **Capacity numbers.** Record how many concurrent labs and RangeBox desktops
  one host supports, and set the queue and per-user limits from measurements.
  Alert when you pass 70% of that capacity.

## Upgrades

- **A changelog that matches releases.** *(Verification note: `CHANGELOG.md`
  was up to date through `5.65.77` and `5.65.78` at the time of writing; the
  original note that it ended at 5.65.12 was stale. Keep generating or updating
  it with every release.)* Operators should see what changed, what to configure,
  and what might break.
- **A "before you upgrade" checklist** inside each release note: new environment
  variables, migrations, settings that changed defaults, and anything that needs
  manual steps (for example cleaning old firewall rules with the egress script).
- **Test upgrades from older versions.** Restore a backup from two or three
  releases back into staging, upgrade it, and run the tests. Operators do not
  always upgrade one version at a time.
- **Dependency policy.** Dependabot is on and versions are pinned. Add a monthly
  update window, make the Python audit blocking, and keep a list of accepted
  exceptions with expiry dates.
- **Compatibility promises.** Decide which things are stable (API paths, lab
  Compose format, export formats, LTI settings, `X-Error-Code` values) and which
  can change. Version the API and announce deprecations a release ahead, since
  the large API is also used by scripts and integrations.
- **Content upgrades.** Labs, quizzes, and workbooks change often. Version them
  so a student halfway through a lab keeps the version they started, and record
  the version in their evidence.
- **Upgrade the platform's own components on a schedule:** base images (Python,
  Node, nginx), Postgres, Redis, Docker, KasmVNC, and the lab base images.
  Subscribe to their security advisories.

## New features

- **Feature flags with a standard pattern.** Passkeys and guest access already
  follow "off until enabled, fail closed". Make that the rule: every feature has
  a flag, a default, an owner, a removal date, and an admin screen showing which
  flags are on.
- **A short design checklist before building:**
  - Who can use it, and who must not?
  - What data does it create, and how long is it kept?
  - What are the abuse cases and rate limits?
  - What happens when it fails, and what does the user see (an error code from
    the catalog)?
  - How is it tested, translated, and made accessible?
- **Make the secure option the easy one.** Provide shared helpers for the things
  features keep re-implementing: per-object authorization checks, pagination,
  rate-limit decorators, upload validation, background jobs, and error
  responses. New code that uses them gets safety for free, and a lint or test
  can flag code that does not.
- **A test that every route is protected.** Generate the list of routes from
  `openapi.json` on each build, fail when a new route has no auth dependency and
  is not on a reviewed public list. The route scan found 44 intentionally public
  routes; that list becomes the allowlist. The same idea works for rate limits
  on public routes.
- **Performance budget for new endpoints:** use `def` rather than `async def`
  when using the database, paginate every list, and have a query-count assertion
  in the test for any endpoint that loads related data.
- **Telemetry from the start.** Each new feature should log a few events (used,
  failed, error code) so you can tell whether it works and who needs help.
  Respect the privacy and consent rules already in place.
- **Plan for scale.** Decide when to add a second backend host, a read replica,
  or a separate lab host. The single worker, memory-based fallbacks (RangeBox
  queue, rate limits), and one Docker host are the places that will limit you
  first, so keep them swappable.
- **Support and documentation with the feature.** An admin note, a
  student-facing explanation, the error messages, and a runbook entry for the
  alerts it can trigger. Write these in the same pull request.

## Process

- **Release checklist** in the repository: tests green, isolation scripts run on
  staging, accessibility scan clean, migration tested on a copy of production
  data, rollback tested, release notes written, deploy window checked. The
  existing release preflight, signed lock, integrity manifest, and quality gates
  are the foundation; extend them rather than replacing them.
- **A risk label on every change** (low, needs review, needs staging soak).
  Anything touching `docker_manager.py`, auth, nginx, migrations, or the
  firewall scripts gets a second reviewer.
- **Post-release review:** after each release, note what broke or confused
  people, and fold it into the checklist.
- **Incident basics:** an on-call contact, a runbook for "lab escape suspected",
  "token leaked", "database full", and "RangeBox down", and a place to post
  status. Practise one scenario a quarter.
- **Keep the ADRs going.** Add one when deciding on migrations, the flag
  pattern, the API compatibility promise, and the scaling plan.

## Suggested first cuts

1. **Generated route-protection test** plus the reviewed public-route allowlist
   (see the route-scan methodology in the
   [backend security and performance review](BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md)).
2. **Move inline migrations to Alembic** and run migrations as a separate
   deploy step, with expand-then-contract notes and a tested rollback.
3. The measure-first performance work from the backend review (P2 hashing
   threadpool, then P1 hot-path DB handlers).
4. Startup configuration checks, readiness/liveness separation, and the release
   checklist file in the repository.

## Related

- [Backend security and performance review](BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md)
- [All-pages skill review and recommendations](ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
- [Documentation update backlog](../DOCUMENTATION-UPDATE-BACKLOG.md)
- [Release 6 scope](../RELEASE-6-SCOPE.md)
- [Deployment runbook](../DEPLOYMENT-RUNBOOK.md)
