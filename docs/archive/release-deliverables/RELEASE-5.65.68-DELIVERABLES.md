# Release 5.65.68 deliverables

Date: 15 December 2026

NTN track seed, guest allowlist picker, and production data sync.

## Changes

- **NTN track.** Added the Non-Terrestrial Systems Security track (`ntn`,
  levels 1–4) and the missing OT level 3 to `seed_curriculum`; admin lab
  discovery now imports `ntn-1-1-bus-telemetry-and-commands` instead of
  reporting `Track 'ntn' not found`.
- **Seed coverage test.** Every lab directory must resolve to a seeded track
  and level; `test_lab_naming.py` guards this so new tracks cannot be skipped
  by discovery.
- **Guest allowlist picker.** The `guest_lab_allowlist` setting now renders a
  searchable checkbox list of labs with select-all-shown, clear, and selected
  count, backed by `GuestLabAllowlist.vue` and unit tests.
- **Data sync.** Ran the curriculum, lab discovery, achievement, and level-quiz
  seeds on production; production and development now have matching custom
  achievement definitions (25) and level quizzes (4 quizzes / 18 questions).

## Verification

- Backend: `989 passed, 666 skipped` locally; full DB-backed run against a
  scratch PostgreSQL `1650 passed, 4 skipped`.
- Frontend: `271 passed`; ESLint 0 errors; a11y baseline passed; i18n baseline
  updated and passed.
- Lab gates: lint 0 errors/warnings; 224 lab.yaml files schema-valid;
  publication audit 0 findings; documentation map current.
- Release preflight: versions agree, lock signed by the release key, integrity
  manifest stable, all triggered CI gates green on `ebe2571b`.

## Deployment

Production and development verified at `/api/version` `5.65.68` and `/health`
healthy. Production has 14 tracks / 65 levels / 224 labs with the NTN lab
imported at draft visibility; development has 17 tracks / 68 levels / 233 labs.
Production rollback images `pre-v5.65.68` are present.
