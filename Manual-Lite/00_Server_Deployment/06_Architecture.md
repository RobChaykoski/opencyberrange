# Architecture

The architecture page describes how SWOCTS Cyber Range runs: the container stack, the network and IP scheme, the firewall model, lab spawning, and wiki delivery. Read it when you operate a range, debug an install, or plan capacity.

## Container stack

The platform runs four core containers defined in `docker-compose.prod.yml`. The backend mounts the Docker socket so it can spawn lab containers and RangeBox desktops on demand.

The diagram shows the core services, their logical roles, and the key mounts. Base-image details are in the table below rather than the diagram, so a base-image bump does not make the architecture look stale.

```mermaid
flowchart TB
    Desktop[Desktop browser]
    Mobile[Mobile browser]
    VPNClient[WireGuard client]

    subgraph Core[Core containers]
        FE[ocr-frontend nginx 80 443]
        BE[ocr-backend uvicorn FastAPI 127.0.0.1 8000]
        DB[ocr-db PostgreSQL 17 5432]
        RD[ocr-valkey Valkey 9.1.3 6379]
    end

    subgraph IdP[Optional identity plane]
        IDP[Institution OIDC or SAML IdP]
        LDAP[LDAP or Active Directory]
        DEX[ocr-dex local test IdP]
        OLDAP[ocr-ldap local test directory]
    end

    Sock[/var/run/docker.sock/]
    LabsDir[Labs directory mount]
    Lab[Lab containers 10.100.x]
    Standalone[Standalone RangeBox 10.50.x]
    LabBox[Exercise RangeBox]

    Desktop -->|HTTPS| FE
    Mobile -->|HTTPS mobile shell| FE
    VPNClient -->|VPN| Lab
    FE -->|proxy| BE
    BE --> DB
    BE --> RD
    BE -->|OIDC / SAML| IDP
    BE -->|LDAP bind| LDAP
    FE -->|/idp proxy| DEX
    DEX --> OLDAP
    BE -->|OIDC test login| DEX
    BE -->|mounts| Sock
    BE -->|mounts| LabsDir
    BE -->|spawns via socket| Lab
    BE -->|spawns via socket| Standalone
    BE -->|spawns via socket| LabBox
    LabBox -.->|attached to| Lab
```

| Container | Runtime | Binding | Role |
|-----------|---------|---------|------|
| `ocr-frontend` | nginx | 80 and 443 | Serves the SPA and the `wiki_data` volume, proxies the API and `/idp` |
| `ocr-backend` | Python + uvicorn / FastAPI | 127.0.0.1:8000 | API, SSO, lab orchestration, firewall apply |
| `ocr-db` | PostgreSQL 17 | internal 5432 | PostgreSQL, `max_connections=300` |
| `ocr-valkey` | Valkey 9.1.3 | internal 6379 | Shared rate-limit counters |
| `ocr-dex` (optional) | Dex | internal 5556, behind `/idp` | Local OIDC test IdP |
| `ocr-ldap` (optional) | OpenLDAP | internal 389 | Local directory for the Dex test stack |

!!! note "Production identity"
    The production deployment uses **TrailGuard Authentik OIDC** for
    single sign-on. Dex and OpenLDAP are the optional local test profile, not the
    production identity provider. The local platform login remains the
    break-glass path.

!!! note "Pinned images are recorded separately"
    The diagram and table name each service by role, not by base image. Exact
    image tags and digests are recorded in `versions.yaml` and the supported
    versions page. This keeps the architecture review stable when a base image is
    patched.

The backend mounts the Docker socket, the labs directory, the workbook volume, and the Exercise Studio templates.

!!! note "Worker count is dynamic"
    The backend image computes its default worker count as `(nproc * 2) + 1`, capped at 9. The production Compose file currently starts a single worker so the scheduler and file-based session state stay on one process; Redis still keeps rate-limit counters shared if you raise that value.

!!! warning "In-memory state is not shared across workers"
    With multiple workers running, a Python dictionary held at module level in one worker is invisible to the others. A value written on one request can read back empty on the next. Any state that must survive across requests uses file-based storage under `/app/run-state` (mode 750, or a private OS temp
directory for local development), not a module-level variable. Keep this in
mind when you debug intermittent empty responses.

## Student access and mobile shell

Students reach the range in one of three ways:

- a desktop browser over HTTPS, using the Vue SPA;
- a phone-width browser, which receives the compact mobile shell with an
  off-canvas navigation drawer and a five-tab bottom bar;
- a WireGuard client, which reaches lab targets under `10.100.0.0/16`.

RangeBox is a browser desktop that runs as a container. An exercise-attached
RangeBox joins the exercise network and carries the flag dock. A standalone
RangeBox runs on its own `10.50.x` network from the **RangeBox** tab. The
backend waits for the VNC port before reporting the desktop ready, and the
deployed count includes containers from creation so the meter is accurate while
a box is starting.

On phones, the embedded RangeBox viewer is intentionally not rendered. The
RangeBox tab shows launch/status controls and a desktop-recommended notice with
an explicit full-screen opt-in. This keeps a small touch screen from presenting
a desktop UI that cannot be operated reliably.

## Network and IP scheme

Student VPN clients live on `10.0.0.x`. Lab networks live under `10.100.0.0/16`, one `10.100.x` subnet per user session.

The diagram shows a client crossing the VPN to reach its lab subnet.

```mermaid
flowchart LR
    Client[Client 10.0.0.x]
    WG[wg0 WireGuard]
    Lab[Lab subnet 10.100.x]
    Client --> WG
    WG --> Lab
```

| Range | Purpose |
|-------|---------|
| `10.0.0.x` | VPN clients (WireGuard) |
| `10.50.0.0/16` | Standalone RangeBox networks, one `10.50.x` subnet per user |
| `10.100.0.0/16` | Lab networks, one `10.100.x` subnet per session |

## Firewall model

The firewall isolates the OCR subnets from external interfaces while leaving published ports reachable. `DOCKER-USER` DROP rules block external interfaces from reaching the OCR subnets. Published ports are unaffected because DNAT in `PREROUTING` runs before the `FORWARD` chain.

The rules apply automatically when the backend starts. The diagram shows the startup sequence.

```mermaid
sequenceDiagram
    participant BE as Backend startup
    participant PM as Peer Manager
    participant DM as Docker Manager
    participant FS as iptables rules.v4
    BE->>PM: POST /firewall/ensure
    BE->>DM: ensure_lab_network_isolation
    BE->>DM: ensure_inbound_isolation
    DM->>FS: persist rules.v4
    Note over BE,FS: ocr-vpn-firewall.service re-applies on boot
```

Because the rules apply on backend start, a reboot self-heals the firewall with no manual step. The rules also persist to `/etc/iptables/rules.v4` and re-apply through `ocr-vpn-firewall.service`. See [How Prerequisite Unlocking Works](../06_Lab_Workflow_Reference/02_How_Prerequisite_Unlocking_Works.md) for related lab-access behavior and [Cannot Reach Lab Target](../07_Troubleshooting/05_Cannot_Reach_Lab_Target.md) for isolation symptoms.

## Lab spawn flow

When a student launches a lab, the backend uses the Docker socket to create a per-session container on a fresh `10.100.x` subnet. If the student chooses RangeBox, the backend also creates a desktop container, attaches it to the exercise network, and waits for the VNC proxy port before reporting it ready.

```mermaid
sequenceDiagram
    participant S as Student
    participant BE as Backend
    participant D as Docker socket
    participant L as Lab container
    participant R as RangeBox desktop
    S->>BE: Launch lab (VPN or RangeBox)
    BE->>D: Create network and lab container
    D->>L: Start on 10.100.x
    opt Browser desktop requested
        BE->>D: Create RangeBox container
        D->>R: Start on lab network
        BE->>R: Wait for VNC port 6080
    end
    BE-->>S: Session running, targets and RangeBox ready
```

For the full session lifecycle see [Lab Lifecycle Overview](../06_Lab_Workflow_Reference/01_Lab_Lifecycle_Overview.md).

## Wiki delivery

The frontend Dockerfile is a multi-stage build: a Node 22 stage builds the SPA, then the nginx stage serves it. Workbook HTML is no longer baked into the frontend image. The `wiki-builder` tool profile runs MkDocs and writes the namespaced tree (`range/`, `course/`, `reference/`, and `index.html`) into the `wiki_data` volume, which the frontend mounts read-only at `/usr/share/nginx/wiki`.

```mermaid
flowchart LR
    Src[Frontend source] --> Node[Node 22 build stage]
    Node --> Dist[dist SPA]
    Dist --> Nginx[nginx runtime]
    Docs[Workbook and Manual-Lite source] --> Builder[wiki-builder]
    Builder --> Volume[(wiki_data volume)]
    Volume --> Nginx
    Nginx --> FE[ocr-frontend serves SPA and wiki]
```

!!! warning "Do not docker cp wiki content"
    Wiki content ships in the `wiki_data` volume. Copying files into the running frontend container with `docker cp` is lost on the next container recreation. To change wiki content, rebuild it with `scripts/build-wiki.sh` and bring the frontend back up if needed.

## Install phase sequence

The full-server installer runs eight phases in order. The diagram shows the sequence.

```mermaid
flowchart TD
    P1[1 Packages] --> P2[2 IP forwarding]
    P2 --> P3[3 WireGuard]
    P3 --> P4[4 Peer Manager API]
    P4 --> P5[5 VPN firewall rules]
    P5 --> P6[6 Firewall ports]
    P6 --> P7[7 Platform install]
    P7 --> P8[8 Verification]
```

## Security model

An impersonation read-only middleware enforces that an admin viewing a student account cannot mutate data: it returns 403 for POST, PUT, DELETE, and PATCH while impersonating, whitelisting only the impersonate, exit, and change-password actions. The admin view is observe-only.

## Schema changes and migrations

Database tables are created with SQLAlchemy `create_all` under a PostgreSQL
advisory lock. Additive compatibility changes for existing databases are applied
idempotently at startup, then Alembic stamps a fresh database or upgrades an
existing one to head. A normal upgrade does not require manual SQL.

Tracked revisions live in `platform/backend/alembic/versions/`; the current head
is **`0053_workbook_answers`**. The evidence ledger was added in
`0052_evidence_engine`; the earlier avatars change is `0004_user_avatar_data`.

Do **not** run `alembic upgrade head` by hand while the backend is serving; the
startup path already does it under a lock. Back up before any upgrade. There is
no supported downgrade: restore the pre-upgrade dump and redeploy the previous
release. Full detail, including the hybrid inline-plus-Alembic model and
recovery steps, is in
[Database schema and Alembic migrations](https://github.com/RobChaykoski/opencyberrange/blob/main/docs/DATABASE-MIGRATIONS.md).

!!! note "Profile avatars are database-backed"
    Avatars are stored as small base64 data URLs in `users.avatar_data`. They do
    not use a shared upload volume, so they survive container rebuilds with the
    rest of the database. The browser resizes images before upload and the
    backend rejects oversized or non-image payloads.
