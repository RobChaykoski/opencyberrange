# Release 5.63.13 deliverables

Date: 2026-11-30

A correctness patch for session flags and issue reporting.

## Session flag fix

`flag_mode: replace` labs were losing their flag at start. The generated Compose
override used `$LAB_FLAG`, which Compose interpolated on the host before the
container started, leaving an empty replacement. The command is now escaped as
`$$LAB_FLAG`, so the container shell substitutes the real session flag.

Affected: 17 labs, including:

- `network-0-2-dns-basics` (the `_note.range.local` TXT record returned `""`)
- `network-0-3-name-or-network`
- `linux-2-2`, `linux-2-3`, `linux-2-5`
- `malware-2-2`, `malware-2-3`
- `web-1-3`, `web-1-4`, `web-11-11`
- `windows-1-5`, `windows-2-1`, `windows-2-2`, `windows-2-5` through `2-8`

A live session was repaired in place for the DNS lab; other running sessions
must be relaunched so they pick up the fixed command.

## Issue reporting

The exercise issue form now has quick options:

- No flag found
- Flag rejected
- Target unreachable
- Workbook problem

Each sets the category and a complete first message; the learner can add detail
and send.

## Level names

Migration `0080_beginning_level_names` replaces the database display names with
RangeBox Foundations, Command Line Files and Networks, Defensive Evidence, and
Applied Challenges.

## Verification

- Backend suites for session flags, lab manifests, and the beginning pathway
  pass; the DB-only `lab_sessions` uniqueness test is not authoritative on
  SQLite.
- Frontend 119 tests pass; production build succeeds; UI-string baseline updated
  for the quick options.
- Alembic head `0080_beginning_level_names`.
