# Release 5.65.2 deliverables

Date: 2026-12-05

A patch carrying the events-page change and the trilingual glossary. No
database migration, no API contract change, and no authorization change.

## What ships

| Change | Files |
|---|---|
| Events page: the soonest event is featured with a **Next up** label; past events move into a collapsed archive at the bottom, newest first, capped at 12 | `platform/frontend/src/components/CommunityEventsCalendar.vue` |
| Multi-day events that started before today remain listed until they end | same |
| Tests for the highlight, the archive, and DOM order | `platform/frontend/src/components/__tests__/CommunityEventsCalendar.test.js` |
| Platform glossary carries French and Spanish labels for all 33 terms | `curriculum-glossary.yaml`, `Workbook/TERMINOLOGY.md`, `Manual-Lite/08_Glossary/01_Glossary.md` |
| OQLF *Vocabulaire de la sécurité informatique* imported: 188 terms with definitions, variants, and the OQLF English line | `glossary/oqlf-securite-informatique.yaml`, `.csv`, `glossary/README.md` |
| i18n plan records the Spanish locale decision as open, plus the string-budget exception | `docs/I18N-IMPLEMENTATION-PLAN.md` |
| 5.65.0 and 5.65.1 deployment records | `docs/RELEASES.md`, `docs/PRODUCTION-DEPLOYMENT-STATEMENT.md` |

## Behaviour notes

- "Archive" means **past but not archived**. The calendar still receives only
  non-archived competitions, so nothing hidden becomes visible. Putting archived
  events in the calendar would be a separate decision.
- Past internal events keep their `/events/{id}` link. If a page is removed
  later, the link dead-ends; it is cosmetic, not an access issue.
- External links keep `safeHttpUrl`, `noopener noreferrer nofollow external`, and
  `referrerpolicy="no-referrer"` in both the upcoming and past branches.

## Verification at tag time

| Check | Result |
|---|---|
| Component tests | 4 passed |
| ESLint on the changed files | 0 errors, 25 bare-string warnings |
| `npm run check:i18n` | PASS after the recorded exception (19 → 25 for this file) |
| `documentation_map.py --check` | PASS, 421 documents |
| `check-links.py --mkdocs` | PASS, 1,371 Markdown files |
| `audit-publication.py --summary` | 0 findings |
| `audit-privacy-exclusions.py` | No findings |
| Security delta review | PASS |

The full backend and frontend suites run in CI on the tag.

## Not included

- No French or Spanish UI. The glossary is the vocabulary layer only; the
  localization wave remains Release 6 scope.
- No database migration. Alembic remains `0080_beginning_level_names`.
- No change to lab runtime, tenancy, or consent enforcement.

## Deployment

Development and production both run 5.65.1 at the time of writing. Rollback is
rebuilding `v5.65.1`; no data rollback is required.
