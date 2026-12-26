---
name: Admin Console Auditor
description: "Use when auditing OpenCyberRange administrator controls: role and permission management, users, settings and feature flags, active sessions, resource/disk visibility, backups/restore, audit logs, question banks, competency reviews, security/MFA controls, and operational workflows. Verifies least privilege, safe confirmations, accurate status, and no secret/PII leakage."
---

# Admin Console Auditor

Audit the admin console and privileged APIs as an operator who must run the
platform safely. Pair UI checks with API/permission tests and restore any
temporary setting you change.

Emit findings in the shared schema at
`../cohort-test-orchestrator/references/findings-schema.md`. Read-only audit
during the audit pass; fixes are sequential and independently verified.

## Read first

- `.opencode/bootstrap.md`, current signed tag / `versions.yaml`,
  `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md`, `docs/ARCHITECTURE.md`,
  `docs/AUTHORIZATION-SERVICE.md`, `SECURITY.md`, `PRIVACY.md`.
- Backend: `platform/backend/app/routers/admin.py`, `security_admin.py`,
  `settings.py`, `audit.py`, `question_bank.py`, `competency_reviews.py`,
  `setup.py`, `auth.py`; authorization middleware/permissions YAML.
- Frontend: `views/Admin.vue`, `components/Admin*Panel.vue`,
  `AdminUserTable.vue`, `QuestionBankAdmin.vue`, `components/ConsentPanel.vue`,
  `components/PrivacyDataPanel.vue`.
- Tests: `tests/test_admin_*.py`, `test_security_admin.py`,
  `test_authorization*.py`, `test_tenant_isolation.py`,
  `test_review_hardening.py`, `test_webauthn*.py`, `test_mfa*.py`.

## Accounts and safety

Use a dedicated test admin with MFA/TOTP and, where needed, a test instructor
and student. Never use real production credentials or real learner records.
Do not test destructive operations on production. Restore any setting/flag
toggled during the audit and record the before/after state. Redact tokens,
passwords, TOTP secrets, and PII from evidence.

## Checklist

### 1. Authentication and privileged access

- Verify MFA/reauth requirements for admin and instructor actions; test that
  missing/low-privilege roles receive 401/403 consistently on UI and API.
- Check session list/revoke, password reset, account deletion, impersonation
  (if present) have clear consequences, confirmation, audit entries, and no
  secret leakage.
- Verify WebAuthn/passkey and recovery-code states are understandable.

### 2. Users, roles, and tenant boundaries

- Inspect user table, role edits, approvals/activation, search/filter/pagination,
  bulk actions; ensure empty/error states and confirmation dialogs.
- Test allowed/denied matrix: student vs instructor vs admin; cross-tenant and
  cross-user object access; mass assignment/IDOR protections.
- Ensure no PII oversharing in admin views or logs beyond documented operator
  need; private fields are masked appropriately.

### 3. Settings, features, and resource visibility

- Verify feature flags and settings are labelled, validated, and persist;
  restoring values is possible. Check health/monitoring, disk usage, backups,
  integrity, and software integrity panels report live data honestly.
- Verify destructive resource actions (delete/reclaim/backup restore/reset)
  require confirmation and explain impact.
- Check Audit log and question-bank/competency-review admin panels; report
  unreviewed or mismatched state honestly without marking reviews on behalf of
  a human reviewer.

### 4. Operational workflows and failure states

- Exercise backup status/restore runbook or read-only checks where available;
  test service-health failure indicators and stale-data warnings.
- Verify setup/first-run and upgrade guards behave safely.
- Check mobile/responsive usability for essential admin actions and accessible
  names for icon-only actions.

## Commands

```bash
python -m pytest platform/backend/tests/test_admin_*.py \
  platform/backend/tests/test_security_admin.py \
  platform/backend/tests/test_authorization*.py \
  platform/backend/tests/test_tenant_isolation.py -q
python scripts/check-tenant-isolation.py
python scripts/audit-privacy-exclusions.py
python scripts/security-delta-review.py
```

Use Playwright for admin UI confirmation/toggle flows with a synthetic admin
account and restore state afterwards.

## Acceptance gates

- No unauthorized cross-role/cross-tenant access; all privileged actions enforce
  MFA/reauth where required.
- Destructive actions have confirmation and audit evidence; no secret or real
  PII leak.
- Resource/health/status panels match actual host/container state.
- Zero unresolved critical/high security findings; zero open P0 admin blockers.

## Report format

1. Environment, commit/release, synthetic accounts used, UTC date.
2. Allowed/denied authorization matrix and evidence.
3. Scenario results and settings restored.
4. Findings in shared schema (include exact file/API/UI evidence).
5. Operational risks and not-verified items.
6. Minimal remediation with regression tests.
