# Release 5.65.40 deliverables

Date: 11 December 2026

Three governance and supply-chain fixes from the roadmap review: a decision
record for tenancy, an API contract gate, and one owner for dependency updates.

## 1. Tenancy decision recorded

`docs/decisions/0016-tenant-isolation.md` states what was previously only
implemented: one database and schema with rows scoped by institution, forced RLS
on every table in `TENANT_TABLES` as the backstop, institution as the tenant key
with the value **derived by trigger and never supplied**, platform admins
crossing tenants by design, and lab content global because courses assign it.

The model itself is unchanged — it was already built and tested
(`app/security/tenant.py`, `app/services/tenant_rls.py`,
`test_tenant_rls.py`). What was missing was the *why*: without it, a future
change could argue for schema-per-tenant without knowing the reasoning, and the
existing `TENANT-ISOLATION-STATUS.md` is a status page, not a decision.

The ADR also bounds two claims rather than implying them: instructor-authored
content is a trusted boundary that student RLS does not contain, and ordinary
admin list reads are logged at the request level, not per row.

## 2. The API contract has a gate

There was no CI check that the exported OpenAPI document matched the running
app, so `openapi.json` (and the generated API manual) could describe routes that
no longer exist.

- **Backend job:** `python scripts/export-openapi.py --check` fails the build
  when the export is stale. The script uses placeholder settings and needs no
  database, so it is safe in CI.
- **Frontend job:** `npm run gen:api` generates TypeScript types from that
  document with `openapi-typescript`.

Types are **generated in CI only** and gitignored. A committed `schema.d.ts`
would be 903 KB of build output in the repository and in the supply-chain lock,
for a file nothing imports yet. When typed call sites are adopted, the generator
is already wired; until then the build proves it works against the current
contract.

## 3. One owner for dependency updates

`renovate.json` and `.github/dependabot.yml` were both configured, so the same
bump could arrive as two PRs. Renovate keeps ownership — it groups minor and
patch updates, pins Docker digests, and gates majors behind the dashboard.
Dependabot is now security-update-only via `open-pull-requests-limit: 0` on all
eight ecosystems, which leaves its advisory-driven updates enabled.

## Verification

- `export-openapi.py --check` passes locally against the current tree.
- `npm run gen:api` produces the types from the exported document.
- Frontend build, tests, lint, and the UI-string budget are unchanged from
  5.65.39 (179 tests).
- `.github/dependabot.yml` parses as YAML with eight ecosystems, all at limit 0.

## Deployment

Repository configuration and documentation only; no runtime code changes. The
image rebuild is a no-op. Alembic stays at `0081_webauthn`.
