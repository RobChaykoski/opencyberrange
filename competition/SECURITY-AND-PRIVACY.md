# Security and privacy

This page points to the evidence rather than duplicating it. The primary
references are:

- [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) — trust boundaries and STRIDE/DREAD threat assessment
- [docs/security/SECURITY-VALIDATION-PLAN.md](../docs/security/SECURITY-VALIDATION-PLAN.md) — isolation and authorization test plan
- [docs/reviews/LAB-ISOLATION-AUDIT.md](../docs/reviews/LAB-ISOLATION-AUDIT.md) — static lab isolation audit
- [docs/RBAC-PBAC-MATRIX.md](../docs/RBAC-PBAC-MATRIX.md) — role and policy matrix
- [docs/DATA-CLASSIFICATION.md](../docs/DATA-CLASSIFICATION.md) — data classes, inventory, retention
- [docs/PRIVACY-DATA-FLOW.md](../docs/PRIVACY-DATA-FLOW.md) and [docs/PRIVACY-AND-DATA-DELETION.md](../docs/PRIVACY-AND-DATA-DELETION.md)
- [docs/TRACKED-EXCEPTIONS.md](../docs/TRACKED-EXCEPTIONS.md) — accepted risks and open findings
- [docs/BACKUP-RESTORE-TEST.md](../docs/BACKUP-RESTORE-TEST.md) and [docs/BACKUP-SECURITY.md](../docs/BACKUP-SECURITY.md)

## Controls in place

- Signed release tags and a signed supply-chain lock; CI verifies the lock,
  integrity manifest, route protection, lab schema, links, and security gates.
- Session isolation with a private lab network per learner session; privileged
  containers and unsafe compose options are rejected by the launcher and static
  audit.
- Backend authorization dependencies with access-matrix, IDOR, route
  authorization, and route-protection tests.
- MFA for privileged local accounts, passkeys/WebAuthn support, session
  revocation, and audited sensitive actions.
- Privacy controls: consent domains, export and erasure workflows, suppression
  ledger that prevents a backup restore from resurrecting deleted accounts,
  and default exclusion of minors from analytics.
- Secrets stay out of the browser and public repository; deployment scripts
  validate configuration and fail closed on placeholder secrets.

## Verification boundary

The repository contains automated tests, CI security gates (CodeQL, Trivy, image
scanning, dependency audit, OpenSSF Scorecard, security delta review), static
isolation audits, and recorded deployment and development restore-drill
evidence. It does **not** contain an independent third-party penetration test
or a compliance certification. Known open items include strengthening the wiki
CSP, completing the `docker_manager.py` review, and finishing host-unit
installation; see [docs/TRACKED-EXCEPTIONS.md](../docs/TRACKED-EXCEPTIONS.md)
and [KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md).
