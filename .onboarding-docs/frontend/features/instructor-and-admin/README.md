# Instructor and admin (frontend)

## Purpose

Give instructors a scoped view of their courses and give administrators the
platform controls: users, roles, catalogue, sessions, settings, reports,
backups, and security events.

## Routes and views

| Route | View | Guard / notes |
|---|---|---|
| `/instructor` | `InstructorPanel.vue` | instructor or admin; `?tab=overview|courses|labs` |
| `/dashboard` | `DashboardRouter.vue` -> `InstructorDashboard.vue` | instructor or admin; students get `StudentDashboard.vue` |
| `/instructor/submissions/:labId` | `SubmissionQueue.vue` | instructor or admin |
| `/admin` | `Admin.vue` | platform admin; opens on `attention` unless `?tab=` selects another tab |
| `/admin/usage` | `components/UsageDashboard.vue` | platform admin |
| `/reports` | `Reports.vue` | instructor or admin |
| `/surveys` | `Surveys.vue` | instructor or admin |
| `/governance` | `Governance.vue` | admin, institution_admin, privacy_officer, or auditor |
| `/contract-review` | `ContractReview.vue` | authenticated; instructors/admins sign reviews |
| `/evidence-review` | `EvidenceReview.vue` | instructor or admin |
| `/capstone-builder` | `CapstoneBuilder.vue` | instructor or admin |

Admin tabs are **Needs attention**, **Users**, **Pending**, **Course catalogue**,
**Exercise library**, **Content quality**, **Sessions & activity**, **Security**,
**System health**, and **Platform settings** in five groups (Overview, People,
Learning, Operations, Configuration). The System health and Exercise library
headers both open the Disk Management modal. The Exercise library also hosts the
NICE coverage panel and provisional review queue. The Workbook upload/build view
is a management view inside Exercise library, not a top-level tab.

Admin panel components include `AdminAttentionPanel.vue`, `AdminPendingTab.vue`,
`AdminUserTable.vue`, `AdminUserEditModal.vue`, `AdminUserDetailsModal.vue`,
`AdminUserTransferPanel.vue`, `AdminSystemTab.vue` and its sub-panels,
`AchievementStudio.vue`, `QuestionBankAdmin.vue`, `SupportQueue.vue`,
`SecurityCenter.vue`, `IdentityProvidersPanel.vue`, `LtiPlatformsPanel.vue`,
`OpenBadgesPanel.vue`, `CourseAnalytics.vue`, `CoursePlanningPanel.vue`,
`CompetencyTaxonomy.vue`, `AuditHistory.vue`, and `HaStatusCard.vue`.

## API calls

| Area | Endpoints |
|---|---|
| Users | `/api/admin/users*`, `/api/admin/users/{id}/...` |
| Roles and security | `/api/admin/security/rbac/*`, `/api/admin/security/events*` |
| Catalogue and NICE | `/api/admin/labs*`, `/api/admin/curriculum/*`, `/api/nice/*` |
| Sessions and system | `/api/admin/sessions/*`, `/api/admin/system/*` |
| Reports | `/api/reports/*`, `/api/admin/stats` |
| Settings | `/api/admin/settings*`, `/api/admin/badges/*` |
| Backups | `/api/admin/system/backup*`, `/restore` |
| Governance | `/api/governance/*` |
| Support queue | `/api/admin/support/requests*` |

## Behaviour that matters

- **Guards are convenience, not control.** The backend re-checks every role and
  tenant. A hidden tab is not a permission.
- **Course scope.** An instructor sees only their courses; an institution admin
  sees their institution. Platform admin routes require the `admin` role.
- **Destructive actions confirm.** Delete, reset, terminate, prune, and restore
  require an explicit confirmation and show the target.
- **Reauth.** Sensitive actions trigger the reauth dialog on `X-Reauth-Required`.
- **Impersonation banner.** When impersonating, a persistent banner and an exit
  action are shown.
- **Report downloads.** The UI shows the report id and integrity metadata, not
  raw learner rows.
- **Admin defaults.** New admin accounts use privacy masking and MFA enrollment
  is required for local admin/instructor sessions.

## Storage

No admin state is persisted in the browser. Filters may live in the URL.
Impersonation state uses `sessionStorage`. Admin privacy-mode preference is
stored per browser in `localStorage`.

## Run and test

```bash
cd platform/frontend
npm run dev
npm test
npm run lint
```

Backend coverage: `tests/test_admin_users.py`,
`tests/test_institution_admin.py`, `tests/test_authorization_matrix.py`,
`tests/test_reports.py`, `tests/test_usage_dashboard.py`,
`tests/test_ha_status_api.py`, `tests/test_docker_prune_images.py`.

## Extension checklist

- Add the route and the guard.
- Add the backend permission; never rely on the UI guard.
- Add a confirmation for a destructive action; prefer `ConfirmDialog.vue` over
  native `window.confirm`.
- Add a test for the denial path.
- Keep the instructor and admin surfaces separate.
- Update the RBAC matrix and the admin docs.

## Related

- [Backend roles and admin](../../../backend/features/roles-and-admin/README.md)
- [Backend analytics and reports](../../../backend/features/analytics-and-reports/README.md)
- [RBAC matrix](../../../../docs/RBAC-PBAC-MATRIX.md)
