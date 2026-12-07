# Platform-enforced lab topology

Status: **decided; contract, audit, and mechanism verified on development**.
Per-lab conversion is phase 2.

## The problem

Every lab declares a `topology` block with nodes and edges. An edge whose
`access` is `internal` or `routed` is a claim about the scenario: the learner is
supposed to reach that tier only through the preceding host. Nothing enforces
the claim.

At spawn the platform creates one bridge per session
(`lab_<user>_<slug>`) and attaches every compose service to it with a static
`10.<second>.<third>.<ip_offset>` address
(`platform/backend/app/services/docker_manager.py`). The student container and
the test harness join the same bridge. A learner can therefore skip the pivot
and reach the protected host directly. The story says "pivot"; the network says
"flat".

This is the systemic finding in `docs/CURRICULUM-REVIEW-BACKLOG.md`: the tests
grade the artifact, not the method. A hint that says "pivot" is not a topology.

## The mechanism

Two pieces already exist and do not need new runtime code:

1. **Opt-out from the student bridge.** A compose service labelled
   `ocr_lab_net: "false"` is skipped by the spawn override and by the
   post-start `network.connect` loop. It stays only on the networks its own
   compose file declares.
2. **A named student network.** The spawn environment exports
   `NETWORK_NAME=lab_<user>_<slug>`. Compose interpolates it, so a lab can
   attach its entry service to the same bridge the student uses under the
   `default` key.

The lab therefore declares tier networks and attaches each service to exactly
the tiers it belongs to:

```yaml
services:
  host-a:                      # entry: student + first hop
    networks: [default, tier-ab]

  host-b:                      # second hop: reachable only from host-a
    labels:
      ip_offset: "32"
      ocr_lab_net: "false"
    networks: [tier-ab, tier-bc]

  host-c:                      # third hop: reachable only from host-b
    labels:
      ip_offset: "48"
      ocr_lab_net: "false"
    networks: [tier-bc]

networks:
  tier-ab:
  tier-bc:
```

`default` is the per-session student bridge created by the platform. The two
tier networks are private to the compose project. The student container joins
only `default`, so `host-b` and `host-c` have no route from it; `host-a` does,
and forwards or proxies the rest.

Top-level `x-ocr-enforce-topology: true` marks a lab as converted. The contract
gate rejects a marked lab whose protected services are still on `default`, or
whose tier services do not form a connected path from the entry.

## Invariants

A lab marked `x-ocr-enforce-topology` must satisfy all of:

1. At least one service is on `default`; at least one service is not.
2. No `ocr_lab_net: "false"` service declares `default` in its networks.
3. Every protected service is attached to a declared non-default network.
4. Every tier network is shared by at least two services, and the
   service-network graph connects every service to a `default`-attached entry.
5. The lab's `topology` edges are consistent with the graph: an `internal` edge
   `A -> B` has a tier network whose only members are `A`, `B`, and any
   router/forwarder explicitly declared between them.
6. Every declared node maps to a compose service. A service on the student
   bridge is matched by its `ip_offset`; a service kept off the bridge
   (`ocr_lab_net: "false"`) must not claim an address and is matched by service
   name instead.

`scripts/check-lab-topology.py --check` enforces 1-4 and 6 for marked labs and
validates the metadata contract for all labs. `--audit` reports unenforced
claims across the tree and writes
`docs/TOPOLOGY-ENFORCEMENT-REPORT.md`.

## Consequence for tests

The harness runs from the tester container on `default`. After conversion it
can reach only the entry host. Test steps that currently do
`ssh {target.host-b}` must run through the entry host, for example:

```yaml
- name: "Reach host-b through host-a"
  command: >-
    sshpass -p '{cred.teller.pass}' ssh -o StrictHostKeyChecking=no
    {cred.teller.user}@{target.host-a}
    "sshpass -p '{cred.appuser.pass}' ssh -o StrictHostKeyChecking=no
    {cred.appuser.user}@{target.host-b} 'whoami'"
  expect: "appuser"
```

This is the point: the test now exercises the same path the learner must take.
A test that cannot pivot is evidence that the topology is not real.

The entry image in `linux-4-3-three-hop-pivot` ships `ssh` but **not**
`sshpass`, and the core image has no SSH client at all. A converted lab
therefore needs one of:

- `sshpass` or a key-based jump in the entry image, so the harness can make the
  second hop;
- a platform test runner that executes steps from the entry container;
- an SSH local-forward chain started once by the tester.

That choice is open for phase 2; the network mechanism does not depend on it.

## Reviewed: direct access is the finding

`linux-9-1-meridian-data-breach-assessment` declared the database as both
`direct` and reachable only through the intranet server. Direct access is the
point of that lab: an exposed MySQL service found through a leaked backup is the
breach the learner assesses. Enforcing a pivot there would invert the lesson, so
the contradictory `internal` edge was removed and the lab is left genuinely
direct. Its steps were already written against the exposed service.

The same contradiction exists in `linux-5-5-capstone-ctf` and
`linux-5-7-black-box-ctf`, where every host is also declared direct. The
capstone's two internal edges were removed for now, so its metadata matches what
the learner faces: every host is exposed. `linux-5-7-black-box-ctf` claims no
chain at all. Turning either into a real chain needs a foothold or a forwarder
on an HTTP-only entry host and a rewrite of the assessment steps, so it is
recorded as a curriculum follow-up rather than done silently.

`linux-midterm-2-full-penetration-test` and
`linux-midterm-3-blind-penetration-test` have the same shape: the core/backend
host is declared direct **and** internal from the perimeter. **Decision
(2026-11-29): treat both as a planned revision.** The metadata and the exams are
left untouched now; the chain, the brief, and the test steps will change
together in a scheduled exam revision, so no learner sits a different exam
mid-cycle. Until then the audit keeps both claims visible rather than hiding
them behind a metadata edit.

## Harness

The contract gate proves the compose file declares tiers; the harness proves the
running project behaves that way.

```bash
python scripts/topology_harness.py --check                 # CI: every plan is complete
python scripts/topology_harness.py --plan --lab linux-4-3-three-hop-pivot
python scripts/topology_harness.py --run  --lab linux-4-3-three-hop-pivot
```

The plan derives two kinds of check from the topology and the compose networks:

- **denial**, context `default` (the student bridge): every node without a
  `direct` edge from `attacker` must be blocked. This is the probe that fails
  while a lab is still flat.
- **positive**, context `tier:<networks>`: for each `internal` or `routed` edge
  `A -> B`, a probe attached to A's tier networks must reach B's port.

`--run` builds the lab under a throwaway project name, starts one probe per
context, waits for the declared entry ports, then removes the project. It needs
Docker and does not touch the deployed platform. Exit code is non-zero when any
check disagrees with the topology.

### Converted labs

| Lab | Tiers | Entry on the bridge | Protected |
|---|---|---|---|
| `linux-4-3-three-hop-pivot` | `tier-ab`, `tier-bc` | `host-a` | `host-b`, `host-c` |
| `linux-4-1-credential-pivot-attack` | `tier-db` | `webserver` | `dbserver` |
| `web-3-3-full-web-to-root` | `tier-db`, `tier-proc` | `webapp` | `dbserver`, `internal` |

`web-3-3` was the capstone whose brief said the database and processing server
were unreachable from outside the application tier while the topology declared
both `direct`. It now matches its own story: the web application is the only
entry, the database is on `tier-db`, and the processing server is on
`tier-proc`. The lab gained the app-tier foothold that the pivot requires: a
support diagnostics tool on the admin dashboard that interpolates its host
argument into a shell, which is what lets the learner reach the two protected
hosts. Its test steps exercise that same path, so the harness can no longer
pass by connecting to the database directly.

`linux-4-1` also needed a metadata correction: it claimed both `attacker ->
dbserver` as direct **and** `webserver -> dbserver` as internal, and labelled
the internal edge `PostgreSQL:5432` although the database image only exposes
SSH. The direct edge is gone and the internal edge is `SSH:22`, which is the
path the steps now exercise: `webserver` -> `dbserver` as `dbadmin` succeeds,
and the student bridge is blocked.

### Pilot converted (2026-11-29)

`linux-4-3-three-hop-pivot` now declares `x-ocr-enforce-topology`, attaches
`host-a` to `default` and `tier-ab`, and keeps `host-b` (`tier-ab`, `tier-bc`)
and `host-c` (`tier-bc`) off the student bridge. The entry image gained
`sshpass` so the automated steps can pivot, and the two host-b steps now run
from `host-a`.

Development run, disposable project, removed afterwards:

| Check | Result |
|---|---|
| 5 harness checks (2 denial, 2 tier positives, 1 entry) | **5 pass** |
| `host-a` -> `host-b` as `appuser` with discovered credentials | `appuser` |
| `host-b` -> `host-c` vault with the API key | token `l4t3r4l` |
| student bridge -> `host-b:22` | **BLOCKED** |

The learner must now pivot; the harness proves it, and the automated steps
exercise the same path. Converting this lab changed `lab.yaml`, so its signed
competency review needs re-attestation.

### Baseline before conversion (development, 2026-11-29)

`linux-4-3-three-hop-pivot`, 5 checks, 2 failures:

| Expect | From | To | Result |
|---|---|---|---|
| open | default | host-a:22 | pass |
| blocked | default | host-b:22 | **fail** |
| blocked | default | host-c:8080 | **fail** |
| open | default | host-b:22 (host-a -> host-b internal) | pass |
| open | default | host-c:8080 (host-b -> host-c internal) | pass |

The student bridge reaches both protected hosts directly: the runtime is flat,
exactly as the audit claimed. The positive checks pass only because every
service is on that same bridge, which is why the denial check is the one that
decides whether a lab is enforced. The project was removed after the run.

## Verification (development, 2026-11-28)

A disposable compose project used the real `linux-4-3-three-hop-pivot` images
with two tier networks and three probe containers. Reachability (SSH 22, or
HTTP 8080 on the core):

| From | host-a | host-b | host-c |
|---|---|---|---|
| student bridge | **open** | blocked | blocked |
| tier-ab | - | **open** | blocked |
| tier-bc | - | open | **open** |

That is the intended path: the student reaches the entry only, the entry reaches
the app tier, and the app tier reaches the core. It also confirms the audit's
definition of enforcement. The project was removed after the run; the deployed
platform was not changed.

## Migration

The audit lists the claims. The first batch, by story dependency:

| Lab | Claim today |
|---|---|
| `linux-4-1-credential-pivot-attack` | database server is directly reachable |
| `linux-4-3-three-hop-pivot` | already declares internal hops; runtime is flat |
| `linux-5-5-capstone-ctf` | web, app, and datastore all direct |
| `linux-5-7-black-box-ctf` | all four hosts are declared `direct`; the chain is not even claimed yet |
| `linux-9-1-meridian-data-breach-assessment` | database is direct |
| `linux-midterm-2-full-penetration-test` | attacker can reach the core server |
| `linux-midterm-3-blind-penetration-test` | attacker can reach the backend |

Device-topology labs (`network-12-*`, `forensics-2-2`, `forensics-2-3`) use
`x-ocr-topology`; they already get point-to-point /29 links from
`topology_engine.py`. They are out of scope until the engine stops attaching
their nodes to the student bridge as well.

The audit can only see claims the metadata makes. `linux-5-7-black-box-ctf`
declares all four attacker edges as `direct`, so its chain has to be declared
before it can be enforced; that is a metadata correction, not a runtime gap.

## Rollout

1. **Contract and audit (done).** `check-lab-topology.py`, CI `--check`, report
   generation.
2. **One pilot.** Convert `linux-4-3-three-hop-pivot`: tier networks, entry
   service on `default`, harness steps pivoted through `host-a`, live spawn on
   development, verify from the student container that `host-b` and `host-c`
   are unreachable directly. The network mechanism itself is already verified
   (see above); what remains is wiring it into the lab and its test steps.
3. **Batch.** Convert the remaining six labs in the table, one PR per lab group,
   each with a live spawn check.
4. **Ratchet.** Turn on `--fail-on-unenforced` in CI so a new lab cannot claim
   an internal edge without a tier network.
5. **Device labs.** Teach `topology_engine.py` to keep topology nodes off the
   student bridge, with the entry node explicitly attached.

Phase 2 changes learner-visible behaviour and must be verified on a running
range before release. It is not part of the 5.61.0 line.
