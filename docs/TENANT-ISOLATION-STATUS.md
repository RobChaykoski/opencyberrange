# Tenant isolation status

The Authorization Service is the first tenant check. PostgreSQL row-level
security is the database backstop for learner-owned records. This page records
what is enforced and what remains.

The current deployment is the **Community / Academic** edition (`lite`,
single-host): it runs with one `default` institution, so the RLS backstop is
transparent to normal use. The backstop is edition-agnostic; multi-tenant
Enterprise operation remains deferred past Release 5.

## Threat-model boundaries

Student-vs-student isolation is the guarantee this page describes. It is not a
claim that every actor is contained.

### Instructor as author is a trusted boundary

Instructors can author lab compose files, workbook markdown, and exercises,
including services with `NET_ADMIN` and inline scripts. A compromised instructor
account is therefore equivalent to a trusted content author, not a contained
student. Student tenant isolation does not limit it.

Controls and expectations:

- Instructor onboarding is a trusted appointment; the role is not self-service.
- Every authored lab still passes the compose validator, the lab isolation
  audit, the metadata validator, and the release review. Those gates stop a
  mistaken lab, not a determined malicious author with merge rights.
- Lab containers do not receive the Docker socket, host network, host mounts, or
  privileged mode. The backend, not the instructor, is the only trusted
  orchestrator.
- Authoring changes are audited and reviewed like code. A compromised
  instructor must be disabled and their recent content reviewed.
- If instructor-vs-instructor containment is required, it is a separate product
  boundary and must be designed as one. Do not infer it from student RLS.

### RangeBox streaming is a per-session proxy

- The browser never connects directly to a VNC port. noVNC and KasmVNC traffic
  is proxied through the authenticated `/api/rangebox/.../vnc` WebSocket.
- The proxy accepts a short-lived, single-use ticket (preferred) or a JWT. It
  requires the session id to belong to the authenticated user and the session to
  be running. Impersonation is read-only.
- A RangeBox is attached only to its own session bridge. It does not share a
  network with another learner's RangeBox or lab.
- nginx rate-limits the RangeBox handshake and the Kasm client is served under
  the dedicated `kasm-headers.conf` policy. Headers do not rate limit; the nginx
  zone does.
- Residual: a stolen live ticket or a compromised browser can drive that one
  session until the ticket is rejected or the session ends. Tickets are
  single-use and short-lived by design.

The lab container boundary and its negative tests are in
[Lab container isolation audit](reviews/LAB-ISOLATION-AUDIT.md).

## Enforced with tenant columns, derivation triggers, and forced RLS

`platform/backend/app/services/tenant_rls.py`, applied by migrations
`0041_tenant_rls_legacy`, `0042_readiness_workflow`,
`0043_readiness_tenant_fix`, `0044_readiness_case_owner`, `0067_course_content_rls`,
`0078_journey_tickets`, and `0082_external_credentials`, and at startup:

**Original set (0035)**

- `courses`
- `course_enrollments`
- `lab_sessions`
- `lab_completions`
- `achievements`
- `learner_snapshots`
- `portfolio_share_tokens`
- `dna_evidence_records`
- `dna_snapshots`

**Release 6 evidence ledger (0052, 0053)**

- `evidence_records`
- `evidence_competencies`
- `evidence_reviews`
- `evidence_appeals`
- `workbook_answers`

The evidence record derives its tenant from the learner. The competency-link
and review tables derive it from the parent evidence record, so a client cannot
choose a tenant on a child row.

**Legacy learner tables (0041)**

- `flag_attempts`
- `review_requests`
- `survey_responses`
- `user_accommodations`
- `accommodation_events`
- `exercise_quiz_attempts`
- `exercise_quiz_feedback`
- `exercise_reactions`
- `exercise_pulse_surveys`
- `course_feedback`
- `course_completion_resets`
- `course_cohort_members`
- `course_staff`
- `quiz_attempts`
- `open_badge_credentials`
- `lti_scores`
- `activity_events`
- `readiness_student_notes`
- `readiness_lab_reviews`

**Learning direction and recognition (0055–0057)**

- `learner_journeys`
- `impact_contributions`
- `stewardship_events`
- `achievement_awards`
- `practice_sessions`
- `practice_session_questions`
- `capstone_plans`
- `competency_contract_reviews`

**Course content (0067)**

- `course_cohorts`
- `course_lab_assignments`
- `course_requirements`
- `survey_attachments`
- `exercise_sets`
- `report_exports`

**Support and external credentials (0078, 0082)**

- `journey_tickets`
- `external_credentials`

That is **49 tables**. The tenant is derived from the owning user, course, or
parent evidence record by a trigger; a client cannot choose
`institution_id`. Background jobs run as the
system principal, an unauthenticated request sees only the default institution,
and administrators run in system mode. A regression test asserts the column,
forced RLS, and all four policies on every table, and probes two newly migrated
tables from two institutions.

## Deliberately not RLS-scoped

These are classified rather than forgotten. Applying tenant RLS to them would
break authentication or remove a global security control.

| Family | Tables | Why |
|---|---|---|
| Tenant source | `users` | The row that defines the tenant. Login reads it before a tenant context exists. Writes are scoped by the Authorization Service and admin query filters. RLS here would either block login or require a pre-auth bypass, so it stays outside the backstop by design. |
| Authentication and identity | `auth_sessions`, `refresh_tokens`, `revoked_tokens`, `sso_sessions`, `sso_login_tickets`, `external_identities`, `rbac_user_roles`, `service_credentials`, `instructor_api_keys`, `wireguard_configs` | Read *before* a tenant context exists; the tenant is resolved from them. Protected by token, role, and secret handling. |
| Security and platform operations | `security_events`, `data_integrity_ledger`, `production_cutovers`, `settings_change_requests`, `retention_runs`, `break_glass_grants`, `impersonation_sessions` | Global by design. `security_events` has its own forced RLS and append-only policies. |
| Consent subsystem | `consent_states`, `consent_events`, `consent_audits`, `consent_jobs`, `consent_revocations`, `consent_suppressions`, `survey_consent_events` | Learner-owned, but the consent gate runs during onboarding and sign-in while the tenant is being established. Already protected by the revocation orchestrator, suppression ledger, and erasure path. Candidate for the next RLS wave after the consent read path is tenant-stamped. |
| Shared definitions | `labs`, `competitions`, `exercise_templates`, `surveys` | Platform-wide catalogue or shared content; not personal data. Competition participation is learner-owned and already covered through `competition_participants` scoping at the service layer. |
| Framework reference data | `nice_components`, `nice_links`, `nice_framework_meta`, `lab_nice_components`, `lab_nice_metadata` | Public NIST reference data and lab-to-component selections. No learner or institution identity. Mappings are validated against the shared catalogue. |

## Required next migration

Course-owned content is complete in `0067_course_content_rls`. The two-institution
probe now covers a course-owned table as well as `course_enrollments`.

For the consent subsystem, first stamp the tenant before the onboarding/sign-in
consent reads, then apply the same pattern. The design is in
[ADR 0010](decisions/0010-consent-rls.md) and is gated on the two-tenant pilot:

1. Stamp `ocr.institution_id` before the consent gate runs.
2. Add `institution_id` to the consent tables.
3. Backfill, then set `NOT NULL`.
4. Enable and force RLS with the tenant policy.
5. Extend the two-institution probe test.

The authentication family remains deliberately outside RLS: those rows are read
before a tenant context exists. See the classification table above.

## Verification

```bash
cd platform/backend
pytest -q tests/test_tenant_rls.py tests/test_evidence_engine.py tests/test_workbook_answers.py tests/test_evidence_appeals.py tests/test_horizontal_privilege.py tests/test_idor_matrix.py
```

Schema and cross-tenant control audit (runtime role, inside the backend
container):

```bash
docker exec -i ocr-backend python - < scripts/check-tenant-isolation.py
```

A second institution is validated with the
[two-tenant pilot](TWO-TENANT-PILOT.md) runbook.

`tests/test_tenant_rls.py` checks every enforced table for the column, forced
RLS, and the four policies, and proves cross-tenant `SELECT`/`DELETE` denial on
newly migrated learner tables.
