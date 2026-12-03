# Release 5.64.0 deliverables

Date: 2026-12-03

A security and learner-affordance release. It closes the disaster-recovery
trust-chain bypass, extends supply-chain coverage to the source that is actually
deployed, and puts one clear next action at the top of the learner home page.

## Trust chain

### `upgrade-from-backup.sh`

The recovery path fetched `origin/main` and fast-forwarded the checkout. It did
not verify a tag, a signature, or the supply-chain lock, so the one script an
operator reaches for in an emergency was weaker than every other deploy path.

It now mirrors the normal deploy:

1. `git fetch --tags --prune` and select the newest stable `vX.Y.Z` tag.
2. Import `docs/release-signing-key.asc` into a temporary `GNUPGHOME` and refuse
   the key unless its fingerprint is the pinned release fingerprint.
3. `git verify-tag`, then parse the signer from the `using ... key <fpr>` line.
   This avoids a substring match on the whole output, which an attacker UID
   could satisfy.
4. Check out the commit the verified tag points at, detached.
5. Run `scripts/supply_chain.py --check` with the signature before building.

`--tag` pins a specific release. `ALLOW_UNSIGNED_MAIN=1` remains the only
bypass, is documented as a controlled development update, and prints a warning.

### Supply-chain coverage

`COVERED_FILES` was a hand-maintained list. It named some `app/` modules but not
the backend package as a whole, and it did not cover `deploy-inplace.sh`,
`upgrade-from-backup.sh`, `setup-range-server.sh`, `manage-users.sh`, or the
frontend source.

`COVERED_DIRS` now hashes every reviewable file under:

- `platform/backend/app`
- `platform/backend/alembic`
- `platform/frontend/src`

`verify_data` also reports a **new** file in a covered directory, so dropping a
module into `app/` cannot go unverified until the next `--update`. The lock grew
from 139 to 892 file entries; CI verifies the signed lock on every run.

## Privileged shell guards

WireGuard addresses from the database were interpolated into a
`docker run --privileged --net=host ... sh -c` script (`_setup_gretap_mirror`)
and into client `PostUp` hooks. A corrupt row would have become host command
execution.

`app/services/network_validation.py` adds `require_ip_literal()`, which accepts
only a canonical IPv4/IPv6 literal. It is applied at the two GRETAP sinks, in
WireGuard client config generation, and in the RangeBox transport probe. The
labs config endpoint returns a clear error instead of generating a config from
an invalid address.

## Learner home page

The dashboard already had a *Next objective* card, but it sat below a stat-pill
row, a quiz button, and a percentage ring. The singular action was the sixth
thing competing for attention.

- The hero now leads with the next exercise: track and level, lab name,
  difficulty and duration, one **Continue** button, and a secondary knowledge
  check when one exists.
- Stats are demoted to a single muted line. The percentage ring is removed.
- Progress is no longer fabricated: the 0% that `Number(null) || 0` produced for
  a learner with no assigned exercises is gone. The empty state says nothing is
  assigned instead.
- `next_objective` carries `difficulty` and `duration_minutes` so the learner can
  judge the commitment before starting.

`scripts/ui-smoke.mjs` now asserts that the hero has exactly one objective block
and at most one primary action, so the rule regresses visibly.

## Verification

- Backend: **843 passed, 643 skipped** (DB-backed tests skip without
  `TEST_DATABASE_URL`).
- New `tests/test_network_validation.py` plus the RangeBox probe cases:
  22 passed.
- Frontend: **123/123 tests pass**; ESLint clean (0 errors).
- Production build succeeds; the bundle budget passes (600 KB per chunk,
  200 KB entry).
- `supply_chain.py --check` passes against the regenerated lock; a probe file in
  `app/services/` is reported as `NEW covered file`.
- No database migration; Alembic head remains `0080_beginning_level_names`.

## Deployment note

`upgrade-from-backup.sh` gains the trust chain in this release, so the copy that
performs this upgrade is still the previous behaviour. The new behaviour applies
from the next run, and from any copy checked out at `v5.64.0` onward.
