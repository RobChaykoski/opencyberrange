# Repository polish and cleanup recommendations — 22 December 2026

Status: **recommendations recorded, not implemented.** Check every item against
the current tree before acting; the signed tag and `versions.yaml` win. The
repository is in good shape at this size (the review found only 6 TODO/FIXME
comments, 1 `console.log`, no backup or leftover files, no bare `except:`, and
complete community files). Polish is mostly about finishing work in flight and
reducing sprawl.

## Verification notes from this pass

- `CHANGELOG.md` is current through `5.65.77` and this `5.65.78` release; the
  review's note that it ended at 5.65.12 was stale. Keep one source of truth
  (`CHANGELOG.md`) and link `RELEASE_NOTES.md` / `README-UPGRADE.md` to it.
- `docs/README.md` already provides a start-here index and intent paths, and
  the documentation register (`docs/documentation/documentation-map.yaml`)
  groups every active document. Extend it with explicit audience paths,
  superseded/archive marks, and keep `check-links.py --mkdocs` in CI.
- The repository root contains an untracked `.onboarding-docs.zip` alongside the
  folder; remove the local artifact if it only duplicates `.onboarding-docs`.
- Native dialog counts differ between scans (the all-pages review found
  `window.confirm`/`prompt` sites; this review mentions `alert()`). Recount
  before migrating.

## 1. Finish the open fixes (biggest visible improvement)

- Compose-escape tests, instructor-visibility approval, and the `${VAR:?}`
  defaults.
- Login hashing in a thread pool, then convert database-only `async def`
  handlers to `def`.
- Replace native confirmation/alert dialogs with the shared confirmation
  component, and fix the two contrast colours.
- Unsaved-changes guard, return-to after login, a real not-found page, and
  per-route titles.

## 2. Break up the oversized files

- **Front end:** `Admin.vue` is about 12,890 lines, `TrackDetail.vue` 6,091,
  `Profile.vue` 5,604, and `InstructorPanel.vue` 5,509. Split each into routed
  sub-views and small components, one tab at a time. That also helps load time,
  since you can add `manualChunks` and lazy-load.
- **Back end:** `admin.py` (about 5,662 lines), `docker_manager.py` (4,779),
  `auth.py` (3,064), `courses.py`, `analytics.py`, and `curriculum.py` each hold
  several concerns. Split by feature into packages (`routers/admin/users.py`,
  `routers/admin/system.py`, and so on) with no behaviour change, and keep the
  existing tests green as you go. Do `docker_manager.py` last and most
  carefully, since it is the most security-sensitive file.
- Do the splits in small pull requests that only move code, so reviewers can
  check them.

## 3. Reduce duplication

- One shared button, badge, card, and empty-state component (`.btn` is defined
  in 11 files and `.empty-state` in 12).
- One error-display component fed by the error catalog, replacing the generic
  messages and the direct reads of `response.data.detail` (about 23 generic
  messages and roughly 330 direct reads at review time).
- Shared backend helpers for pagination, per-object authorization checks, and
  upload validation.

## 4. Tidy the repository root

The root has about 69 entries, including `.onboarding-docs` and
`.onboarding-docs.zip` side by side, `.opencode`, `.forgejo` next to `.github`,
several top-level product folders (`RangeBox`, `RemnuxBox`, `UbuntuBox`,
`Workbook`, `Manual-Lite`), and many top-level policy files (BRANDING,
BUILD_NOTICE, GOVERNANCE, LICENSING, PRIVACY, SUPPORT, THIRD_PARTY_*).

- Remove `.onboarding-docs.zip` if it only duplicates the folder, and check
  whether `.opencode` and `.forgejo` are still used.
- Move policy and notice files into a `docs/policies/` folder, keeping only
  README, LICENSE, SECURITY, CONTRIBUTING, and CODE_OF_CONDUCT at the top.
  Update links.
- Group the box images and content folders under clear parents (`images/` and
  `content/`).
- Check that `CHANGELOG.md` is kept up to date, and pick one source of truth;
  link `RELEASE_NOTES.md` and `README-UPGRADE.md` to it.

## 5. Documentation

- Add an index page with a "start here" path for each audience (student,
  instructor, admin, developer), mark old or superseded pages, and run a link
  checker in CI. (`docs/README.md` and the documentation register already cover
  part of this; strengthen the audience paths and archive labels.)
- Keep ADRs short and listed in one index, with status (accepted, superseded).
- Add the release checklist, the error-code table, and the safety-message copy
  where contributors will find them.

## 6. Code hygiene

- Replace the `print()` calls in backend application code with logging, and
  remove the one `console.log`.
- Resolve or ticket the 6 TODO/FIXME comments, with an issue number in each.
- Add Prettier and `.editorconfig` for the front end, and make sure `ruff` runs
  (and formats) in CI. `pyproject.toml` exists, so confirm what rules it enables,
  then add a type checker for the auth, compose, and upload code.
- Turn on the lint ratchets (`no-alert`, accessibility counts, i18n baseline)
  and lower the baselines each release.

## 7. Content and UI polish

- Make wording consistent: pick one name per concept (Events vs Competitions,
  Exercises vs Labs, Course catalogue vs Courses) and use it in the UI, docs,
  API names, and the command palette. The routes already note "competition" is
  the internal name for "event".
- Do a spelling and tone pass on lab text, hints, and quizzes, and run the
  French strings through the fr-CA glossary.
- Visual pass: spacing scale, type scale, icon sizes (16 to 20 px controls are
  small), consistent empty and loading states, and skeletons instead of blank
  pages.
- Check every page at 360 px, 200% zoom, dark and light themes, and with
  keyboard only.

## 8. Final pass before a release

Run the full test set (pytest, front-end tests, lint, bundle size, i18n and
accessibility baselines, Playwright smoke), run the isolation scripts on
staging, then read the release notes as if you were a new instructor. If
anything surprises you, fix the product or the note.

## Suggested order

1. Finish section 1 (security and quality fixes).
2. Do the root tidy and the changelog fix (section 4), which are quick and make
   the project look cared for.
3. Add lint and format rules (section 6), so cleanup stays clean.
4. Split the large files gradually (section 2), one or two a week, alongside
   feature work.
5. Documentation and content polish (sections 5 and 7) before a public release
   or a new term.

## Related

- [All-pages skill review and recommendations](ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
- [Backend security and performance review](BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md)
- [Release safety and operations recommendations](RELEASE-SAFETY-RECOMMENDATIONS-2026-12-22.md)
- [Student Lab Workspace MVP](../STUDENT-LAB-WORKSPACE-MVP.md)
- [Documentation update backlog](../DOCUMENTATION-UPDATE-BACKLOG.md)
