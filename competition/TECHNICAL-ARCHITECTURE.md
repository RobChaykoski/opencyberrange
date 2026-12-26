# Technical architecture

The authoritative architecture record is
[docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md), with deployment shape and
sizing in
[docs/DEPLOYMENT-TOPOLOGY-AND-SIZING.md](../docs/DEPLOYMENT-TOPOLOGY-AND-SIZING.md),
supported pins in [docs/SUPPORTED-VERSIONS.md](../docs/SUPPORTED-VERSIONS.md),
and architecture decisions in [docs/decisions/](../docs/decisions/).

## Summary

- **Frontend:** Vue 3 single-page application served by nginx, with TLS, the
  `/api` reverse proxy, wiki hosting, and embedded surfaces.
- **Backend:** FastAPI application with PostgreSQL as the system of record,
  Valkey for rate-limit counters, and a scheduler for expired-session cleanup,
  consent jobs, backups, and revocation pruning.
- **Lab runtime:** Docker Engine with per-session private networks, a
  docker-socket-proxy, and lab containers launched from reviewed compose files
  and `lab.yaml` metadata.
- **RangeBox:** in-browser desktops for standalone practice and exercise
  sessions; noVNC or KasmVNC transport selected by the running image.
- **VPN:** WireGuard peer management for labs that require direct network
  access.
- **Content pipeline:** lab definitions, tester manifests, competency
  contracts, workbooks, and generated documentation are validated in CI.

## Trust boundaries

The request path, data stores, lab runtime, and VPN boundary are diagrammed in
[docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md). Isolation controls are
described in
[docs/security/SECURITY-VALIDATION-PLAN.md](../docs/security/SECURITY-VALIDATION-PLAN.md)
and the static audit in
[docs/reviews/LAB-ISOLATION-AUDIT.md](../docs/reviews/LAB-ISOLATION-AUDIT.md).
The main boundaries are learner-to-learner, learner-to-instructor,
instructor-to-admin, tenant-to-tenant, learner-to-host, and platform-to-GRC.

## Interfaces and data

- **API contract:** [docs/_project_overview/API-CAPABILITIES.md](../docs/_project_overview/API-CAPABILITIES.md)
  and [openapi.json](../docs/_project_overview/openapi.json) — 556 paths, 624
  operations at the current export.
- **Data dictionary:** [docs/_project_overview/DATA-DICTIONARY.md](../docs/_project_overview/DATA-DICTIONARY.md)
  and [docs/CONCEPTUAL-DATA-MODEL.md](../docs/CONCEPTUAL-DATA-MODEL.md).
- **Implementation references:** `platform/backend/app/`,
  `platform/frontend/src/`, `platform/labs/`, `RangeBox/`.

## Reproducibility

Release verification is tied to a signed tag, the signed
`supply-chain.lock.json`, and the runtime software-integrity manifest. The
release checklist is in [docs/RELEASES.md](../docs/RELEASES.md). Build inputs
and deployment scripts are covered by the lock; changes under the backend app,
Alembic migrations, frontend source, workflows, or scripts fail closed if the
lock is not refreshed and signed.

## Architectural limits

Single-host Compose is the reference deployment. HA/Kubernetes, federation, AI
Mentor, and complete localization are future/design work recorded in
[docs/RELEASE-6-SCOPE.md](../docs/RELEASE-6-SCOPE.md) and
[ROADMAP.md](ROADMAP.md).
