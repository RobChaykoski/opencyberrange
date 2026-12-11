# ADR 0016: Tenant isolation model

Status: **accepted** (describes the implemented model)
Date: 11 December 2026

## Context

The platform records learner data for more than one institution on the same
installation. Multi-institution operation is available in the Enterprise
edition; the Community/Academic deployment runs a single `default` institution,
so the controls described here are transparent in normal use but must already be
correct the first time a second institution exists.

Before this record, the model was implemented in `app/security/tenant.py`,
`app/services/tenant_rls.py`, and the Authorization Service, and described in
`docs/TENANT-ISOLATION-STATUS.md`. That page is a *status* document: it records
what is enforced and what is excluded. Nothing recorded **why** the shape was
chosen, so a future change could reasonably have argued for schema-per-tenant
without knowing the reasoning. This ADR supplies the decision and the reasoning.

## Decision

### 1. Isolation mode: one database, one schema, rows scoped by institution

Tenant-scoped tables carry `institution_id VARCHAR(64)`. Isolation is enforced
twice:

- **Authorization Service** — the object-level check every request passes
  through. It resolves the caller's institution from the server-loaded `User`
  row and decides whether the object is visible.
- **PostgreSQL row-level security** — `FORCE ROW LEVEL SECURITY` with select,
  insert, update, and delete policies on every table in
  `app/services/tenant_rls.TENANT_TABLES`, keyed on the
  `ocr.institution_id` / `ocr.system_admin` GUCs set per session.

Schema-per-tenant and database-per-tenant were rejected: they multiply migration
work per tenant, complicate the connection pool that already bounds capacity,
and buy separation this product does not need at its scale. Row scoping with a
forced-RLS backstop gives the property that matters — an application bug leaks
no rows — without a per-tenant operational surface.

### 2. The tenant is the institution

`institution_id` on the user is the tenant key. Courses, enrolments, sessions,
completions, evidence, badges, notes, and journey tickets belong to an
institution through their owning user or course. Where a table has both, the
course wins, because a course is what an institution actually runs.

The value is **derived, never supplied**: a trigger on insert copies it from the
owning user or course. A client cannot choose its tenant, and a bug cannot
silently write a row into the wrong one.

### 3. Platform administrators cross tenants; nobody else does

A platform `admin` runs with `ocr.system_admin = true` and sees every
institution. That bypass is a deliberate, narrow exception:

- It is set only from the server-loaded role, never from a token claim.
- Impersonation and cross-tenant exports record an audit entry. Ordinary admin
  list reads do not each write an event — the access is logged at the request
  level by the route audit, not per row.
- `institution_admin` and `instructor` are scoped to their own institution.

### 4. Lab content is global; courses assign it

Labs, `lab.yaml`, workbook chapters, and the question bank are **curriculum**,
not tenant data. They carry no `institution_id` and are readable by every
institution. An institution gains access to a lab by assigning it to a course,
and that assignment is what is scoped.

This distinction is what keeps the tenant model small: the content catalogue
never needs a per-tenant copy, and a new institution gets the whole curriculum on
day one.

### 5. Rows with a null institution are global

`institution_id IS NULL` is treated as visible to all institutions by the RLS
policy. It is reserved for platform content and for rows written before tenancy
existed; new learner rows always receive a value from the derivation trigger.

## Consequences

- Adding an institution is data, not code: an `institutions` row, users with the
  new `institution_id`, and an `institution_admin`. No deployment change.
- A table added to `TENANT_TABLES` gets columns, derivation, indexes, and
  policies from one place. `test_tenant_rls.py` asserts that every listed table
  has the column, forced RLS, and all four policies, so drift fails in CI rather
  than in production.
- Two boundaries are **out of scope** and are documented rather than implied:
  instructor-authored content is trusted (a compromised instructor is a trusted
  author, not a contained student), and RangeBox streaming is a per-session
  authenticated proxy rather than a tenant-scoped resource. Both are recorded in
  `docs/TENANT-ISOLATION-STATUS.md`.
- If an institution ever authors its own labs, that needs a `visibility`
  (`global` | `institution`) column on the content tables and a policy change.
  The design leaves room for it; nothing is built for it today.

## References

- `app/security/tenant.py` — request-scoped tenant and GUC values
- `app/services/tenant_rls.py` — table list, derivation, policies, `apply()`
- `docs/TENANT-ISOLATION-STATUS.md` — enforced scope and excluded boundaries
- `platform/backend/tests/test_tenant_rls.py` — derivation, hiding, and drift tests
- ADR 0006 (identity and platform roles), ADR 0010 (consent RLS)
