# CI enforcement, secrets hygiene, and privacy operations recommendations — 22 December 2026

Status: **recommendations recorded, not implemented.** Check every item against
the current tree and GitHub settings before acting. GitHub branch protection,
code-scanning settings, and history rewrites are operator actions outside the
repository; nothing here has been applied to GitHub or to git history.

## 1. What the repository already has

- A local pre-commit hook (`.githooks/pre-commit`) that runs a security delta
  review and a signed-lock check on staged files. It only works when each
  contributor runs `git config core.hooksPath .githooks` (documented in
  `CONTRIBUTING.md`).
- CI on pull requests and pushes to `main` (`ci.yml`), plus CodeQL, Trivy, image
  scan, Scorecard, dependency audit, `security-delta.yml`, `quality.yml`, and a
  nightly UI smoke.
- `CODEOWNERS`, a pull request template, issue templates, and Dependabot.
- Not present: `.pre-commit-config.yaml`. Branch protection/ruleset state is
  not visible from the repository and must be confirmed in GitHub settings.

## 2. Cleanup and contribution rules

Write these as a short contributor rule page and link it from the pull request
template, with every rule pointing at the check that enforces it.

| Rule | Enforced by |
|---|---|
| No native confirmation/alert dialogs; use `ConfirmDialog` and `Toast` | ESLint `no-alert` with a baseline count |
| No `console.log` and no `print()` in application code; use logging | ESLint `no-console`, ruff `T201` |
| No new hard-coded UI strings | existing `check:i18n` baseline |
| No new accessibility violations | existing `check:a11y` baseline plus axe in the smoke test |
| No `outline: none` without a replacement, no duplicate shared CSS | stylelint |
| No raw `v-html` without sanitizing | ESLint `vue/no-v-html` (already an error) |
| Every route has auth or is on the reviewed public list | generated route-protection test |
| Every list endpoint is paginated; database-only handlers are `def`, not `async def` | custom ruff/AST check or a test |
| New error uses a code from the catalog, and every code has English text | test that reads the error catalog |
| Schema changes go through Alembic, not startup `ALTER TABLE` | check that fails if `ALTER TABLE` is added to `main.py` |
| No new file over about 1,500 lines | size check with an allowed-exceptions list that only shrinks |
| No TODO without an issue number | grep check |
| No secrets, no `change-me` defaults in production Compose | secret scan plus the startup check |
| Formatting is automatic | Prettier and `ruff format` in CI |
| Changelog entry for every user-visible change | check that `CHANGELOG.md` changed |
| Every new feature has a flag, tests, docs, and an error-catalog entry | pull request template checklist reviewed by CODEOWNERS |

For rules that start with existing violations, use the existing baseline
pattern (i18n and accessibility gates): record today's count, fail if it grows,
and lower it each release so nobody is blocked on day one.

## 3. Making GitHub enforce it

1. **Branch protection or a ruleset on `main`** (Settings, then Rules) is the
   step that actually enforces checks:
   - require a pull request with at least one approval;
   - require review from code owners;
   - require status checks to pass, naming each required check (lint, tests,
     baselines, route-protection test, security delta, CodeQL) using stable job
     names;
   - require branches to be up to date before merging;
   - block force pushes and deletion of `main` (the repository has forced
     updates in its history);
   - optionally require signed commits and include administrators so nobody can
     bypass the ruleset.
2. **Ensure each check runs on `pull_request`.** A check that never reports can
   block merges.
3. **Add the new checks as CI jobs** using the existing gate pattern (a small
   script that exits non-zero) in `quality.yml` or `ci.yml`.
4. **Keep local hooks as convenience, not enforcement.** Add
   `.pre-commit-config.yaml` (or extend `.githooks`) for fast feedback with
   ruff, Prettier, ESLint on staged files, and secret scanning; CI repeats them.
5. **Use CODEOWNERS for sensitive paths:** `docker_manager.py`, auth services
   and routers, nginx configs, security scripts, the Compose validator,
   workflows, and lock files.
6. **Pull request template** with a short checklist matching the table above
   (tests, error codes, flag, docs, migration, risk label).
7. **Optional merge queue** if merging becomes frequent, so checks run on the
   combined result.
8. **Pin workflows by SHA and keep `permissions: contents: read` as the default
   in each workflow.**
9. **Enable GitHub secret scanning with push protection and Dependabot security
   updates** in repository settings.

Rollout: add checks in report-only mode (`continue-on-error: true`) for a week,
read the output, set baselines to today's numbers, make checks required, then
turn on branch protection once required checks are green for a few days.
Announce rules in `CONTRIBUTING.md` with exact local commands (`npm run lint`,
`npm run check:i18n`, `pytest -q`, `ruff check`), and review baselines monthly.
GitHub rulesets can be exported as JSON and kept in the repository for a
repeatable setup.

## 4. Preventing and cleaning up secrets

### Prevention

- **Keep sensitive files out of the working tree.** `.gitignore` should cover
  `.env*` (not `.env.example`), keys and certificates (`*.pem`, `*.key`,
  `*.pfx`, `*.p12`, WireGuard configs), database dumps and backups, archives
  (`*.zip`, `*.tar*`), `node_modules`, build output, test/smoke artifacts, and
  local editor/agent folders. Keep real configuration outside the repository
  and only `.example` files in git.
- **Pre-commit hook** for secret scanning (`gitleaks` or `detect-secrets`) on
  staged files, blocking large files (for example over 1 MB) and forbidden
  extensions. Hooks can be skipped, so treat them as help only.
- **At GitHub:** secret scanning with push protection (plus custom patterns for
  this repository's token formats), branch protection/rulesets on `main` and
  tags, push rules for `*.pem`, `*.key`, `*.env`, `*.zip`, and a required CI job
  scanning the pull request diff, file sizes, and `change-me` defaults in
  production Compose files.
- **Fake data only in tests and docs.** Reject real-looking emails, student IDs,
  and IP addresses outside the reserved documentation ranges (`192.0.2.0/24`,
  `198.51.100.0/24`, `203.0.113.0/24`, `example.com`); this is already the basis
  of `scripts/audit-publication.py`.
- Limit who can push: forks or branches and pull requests, few write accounts,
  expiring tokens, and organization-wide 2FA.

### If a secret is pushed: rotate first

1. Treat it as compromised from the moment it was pushed, even in a private
   repository.
2. Revoke and replace it (JWT secret, database password, LTI/SSO keys, WireGuard
   keys, API tokens). Rotating a JWT secret signs everyone out; plan the cutover
   and check logs for use of the old one.
3. Check access logs and the audit trail between the push and rotation.
4. Only then clean history.

History cleanup: remove the value from current files in a normal commit, rewrite
history with `git filter-repo` (or BFG) on a fresh mirror clone, force-push
branches and tags (needs protection briefly relaxed), and have everyone
re-clone. Handle pull-request refs and forks through GitHub Support, fork
owners, releases/attachments/packages/images, Actions logs/artifacts, issues,
comments, wiki, and discussions. Re-sign tags and the supply-chain lock (a
history rewrite invalidates signatures and hashes). Search again for the old
value across the repo, built images, and wiki. Non-secret large files can use
the same tools, but if history is widely shared it is often better to delete
going forward and consider Git LFS. Personal data exposure is a privacy
incident: record what was exposed, for how long, and to whom; follow the
institution's breach process promptly. Bad code or releases should normally be
reverted with a patch release, not history rewriting.

Make cleanup easier next time with a short "secret pushed" incident runbook
(rotation list per secret type, owners, exact `filter-repo` commands, checklist),
a secrets inventory, scheduled rotation, and a periodic full-history `gitleaks`
run (including early commits, tags, and the `.onboarding-docs.zip` archive in
the repository root). After any rewrite, run the full test suite and release
lock check and note it in the changelog.

## 5. Privacy erasure operations (GDPR Article 17 style)

Not legal advice: have the privacy officer or legal contact approve the final
process and confirm which laws apply.

### What the platform already has

- **Account erasure** shared by the admin and self-service paths: deletes the
  account and user-owned rows, anonymises security and audit records, removes
  external state (WireGuard peer, lab containers). It commits the database first
  and treats external cleanup as best-effort, blocks deletion of the last admin,
  and will not delete a course other students use until it is transferred.
- An **erasure ledger** (`erasure_ledger.append_erasure`) recording what was
  erased and when without keeping the personal data.
- Course retention runs (`due`, `preview`, `complete`, `runs` in `admin.py`)
  with a preview-then-complete pattern.
- Self-service `delete_my_account` and data export (`export_user_data`).

### 1. The request

Use one intake form (an issue template in a private repo or a ticket) with:
request ID, date received, how it arrived (email, in-app, instructor, LMS); who
is asking (data subject or someone acting for them with proof of authority, and
for minors a parent/guardian); what they want (erasure, restriction, export, or
correction); identity verification (how checked, no more data than needed);
systems they used; **due date one month from receipt** (extendable by up to two
more months for complex requests, with notice within the first month); owner
(privacy officer) and approver. Keep the request record minimal and do not copy
the erased data into the ticket.

### 2. Scope: where can this person's data be?

Maintain a standing data map (start from `DATA-CLASSIFICATION.md` and
`DATA-DICTIONARY.md`) with one row per system: platform database, lab and VPN
state, backups, logs and metrics, email/notifications, SSO/LMS/LDAP, GitHub
repositories, support/analytics tools, and third-party processors. For each,
record erasure method and owner. Search each system by the person's identifiers.

### 3. Decide

Check lawful reasons to keep data (Article 17(3): legal obligations, legal
claims, public-interest records, academic records that must be kept; verified
credentials may be affected and have a revocation flow). Record the decision and
reason. If any part is refused, tell the person why and their right to complain
to the supervisory authority or seek a judicial remedy. Handle conflicts where
the person's data is inside other people's records (shared team, owned course,
forum posts); transfer or anonymise first where the platform blocks deletion.

### 4. Repositories need their own rules

Personal data in a GitHub repository can live in commit metadata, issues, pull
requests, comments, reviews, discussions, wiki, Actions logs/artifacts, release
notes, packages/images, files (test data, screenshots, logs, onboarding docs,
lab data), forks, and clones. Prevent it first: use `noreply` commit addresses,
fake test data, and the secret/personal-data checks above. On a request, remove
content going forward (edit/delete, delete Actions runs/artifacts, check edit
history). For commit author data, use `.mailmap` for display and rewrite history
only when data is sensitive or counsel/policy decides; rewriting breaks signed
tags and the supply-chain lock. Ask fork owners to remove data and GitHub
Support to remove cached views, and state clearly what cannot be guaranteed in
other people's copies. Cover every repository in the organization, including
archived and private ones, ideally with a report-only search script.

### 5. Execution runbook

One person performs each system action and another checks it: freeze the account;
export first if requested (Article 15/20); run platform erasure after resolving
blockers; clean other systems; record the backup position ("present until
{expiry date}; re-erased if restored"); notify third parties/processors
(Article 19); search identifiers again to confirm removal.

### 6. Completion record and reply

Record request ID, dates received/completed, deadline compliance, systems
checked and action per system, who performed and verified, data retained with
legal reason and review/delete date, third parties notified, platform erasure
ledger entry ID, message sent date, and privacy officer sign-off. Reply in plain
language: complete, what was erased, what was kept and why, what remains in
backups and when it expires, who else was told, and the right to complain
(without including erased data). Add automation/ticket checks so a request
cannot close until the checklist is complete; remove personal details from the
request after a short period, keeping only request ID, dates, and actions.

### 7. Keep it compliant

Retention schedule per data type enforced automatically; quarterly dummy
erasure test timed end to end; keep the erasure ledger and re-apply it after any
restore (and test that); log the process without personal data; keep records of
processing, privacy notice, and contact point visible in the app; add a "personal
data in this repository" rule to contributing docs and the pull request
template.

## Related

- [Release safety and operations recommendations](RELEASE-SAFETY-RECOMMENDATIONS-2026-12-22.md)
- [Compliance, post-quantum, and vector search recommendations](COMPLIANCE-PQC-AND-SEARCH-RECOMMENDATIONS-2026-12-22.md)
- [Backend security and performance review](BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md)
- [Documentation update backlog](../DOCUMENTATION-UPDATE-BACKLOG.md)
