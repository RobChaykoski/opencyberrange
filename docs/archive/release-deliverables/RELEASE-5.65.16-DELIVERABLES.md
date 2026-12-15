# Release 5.65.16 deliverables

Date: 8 December 2026

A feature patch. It ships the Career GPS navigation contract — position, routes,
and pivot analysis over competency evidence — and records the Release 6 chart
surface that will render it. No existing behaviour changes.

## Navigation contract

Two new read-only endpoints, consent-gated on `cyber_gps` (not default-granted;
`403` with `X-Consent-Status` when revoked):

- `GET /api/navigation/position` — the learner's position (anchor role, held
  competencies, territory counts), ranked destinations, and nearby roles.
- `GET /api/navigation/route/{role_id}` — the ordered gaps to one destination,
  one lab per gap drawn from the 223 competency contracts, a duration band from
  the chosen weekly pace, and the pivot analysis.

Pivot scoring uses four separately-sourced factors: competency similarity
(cosine against required levels, 0.40), evidence similarity (share of the
destination with any evidence, 0.25), experience similarity (share practised
more than once, 0.20), and path synergy (competency overlap between origin and
destination roles, 0.15). A factor that cannot be computed renormalises the
remaining weights and is reported in `weights_applied`; it never counts as zero.

`transferred_percent` is what counts toward the destination.
`retained_percent` is 100 and `lost_percent` is 0 by construction: what the
destination does not need is banked, still counts toward the roles that require
it, and stays in the record.

Three integrity rules are enforced rather than documented:

- Below five pieces of evidence the distance is `unmeasured` with a reason, not
  `0%` to every role.
- Confidence is an evidence index and a band, never a probability.
- Calibration against outcomes ships as `available: false` with the inputs it
  would need, because this deployment has no completed-route history. No
  invented figure ships.

`docs/NAVIGATION-CONTRACT.md` records the contract, the bias controls, and what
is deliberately deferred — evidence tiers, decay, Bayesian updating,
similar-learner recommendations — with the data each needs.

## Release 6 scope

`docs/RELEASE-6-SCOPE.md` now scopes the **Career GPS charts (6.1)** as pillar 8:
position map, route chart, transfer chart, and the constellation. The rules
attached to them: 2D first on the existing ECharts chunk, 3D opt-in and lazily
imported behind a bundle gate, fog as emphasis rather than access, unmeasured
stays visible as unmeasured, and no single composite reliability score until
route outcomes exist to calibrate against.

The two existing GPS documents (`CAREER-GPS-SCHEMA.md`,
`CAREER-READINESS-AND-GPS.md`) now distinguish the direction finder from the
navigation contract, so the two are not confused for one another.

## Verification

- Backend: 1598 passed, 5 skipped (the shell-only restore-drill tests).
- Frontend: 133 passed.
- `npm audit`: 0 vulnerabilities.
- Signed supply-chain lock covers 908 files and 223 lab hashes.
- OpenAPI export (543 paths / 607 operations), API manual, and documentation
  map current; content-alignment, publication audit, and release-proof gates
  pass.

## Deployment

No migrations. Alembic stays at `0080_beginning_level_names`. Both images are
rebuilt for the version bump. The wiki rebuild is what publishes the learning
resource pages and the Further Reading sections added since 5.65.15.
