# Connected journeys (Release 7)

Status: **7.1 implemented (contract, registry, campaign manifest, validator)**.
The journey engine, campaign state, and tickets follow.

## Principle

Connect labs through **evidence and state**, not by keeping containers running.
A lab declares what it receives, produces, changes, unlocks, and verifies. A
later lab consumes an accepted artifact, not a flag.

## The contract

Every connected lab declares five things:

```yaml
journey:
  campaign: linux-exposure-to-response
  stage: discover
  sequence: 1
  consumes:
    - artifact_type: asset_record
      competency: NET-031
      required: true
      minimum_verification: automated
  produces:
    - artifact_type: configuration_assessment
      competency: NET-033
      verification: [automated, instructor_review]
  state_changes:
    - entity: asset
      field: ssh_assessment_status
      value: assessed
  unlocks:
    all_of:
      - artifact_type: configuration_assessment
        status: accepted
  carry_forward:
    - evidence.host_key_fingerprint
    - service.authentication_methods
  reset_policy:
    infrastructure: recreate
    campaign_state: retain
    learner_evidence: retain
```

A lab without a `journey` block is standalone and behaves exactly as before.

## Three state layers

| Layer | Contents | Lifetime |
|---|---|---|
| **Disposable infrastructure** | Containers, networks, temporary credentials, vulnerable configuration, captures | Rebuilt every attempt |
| **Persistent campaign state** | Assets, services, identities, findings, unresolved questions, controls, coverage, decisions | Across connected labs |
| **Learner evidence** | Asset records, evidence indexes, findings, timelines, detections, attack paths, remediation, reflections | Per course policy (see 6.5) |

Containers never cross a lab boundary. The campaign state does.

## First journey: Linux exposure to response

`platform/backend/app/data/campaigns/linux-exposure-to-response.yaml`

| Stage | Labs |
|---|---|
| Discover | SSH Service Detection, Multi-Service Discovery, Non-Standard Port Discovery, NSE Script Enumeration, Version-Specific Vulnerability Identification |
| Assess | SSH Basic Login, SSH File Discovery, SSH History Analysis |
| Expand | SMB Share Enumeration, SNMP Breadcrumb Trail, Password Hash Cracking, Credential Exposure Cascade |
| Escalate | SSH Privilege Escalation, SUID Maze, Credential Pivot, Three-Hop Pivot |
| Respond | Live IDS Detection, Brute Force Detection |
| Defend | Firewall Policy Hardening (Network track) |

All 19 labs carry the contract; the defensive follow-up consumes
`detection_coverage` and `attack_path` and produces `remediation_plan`, so the
journey ends in a control change rather than a flag. The learner view is
`/campaign`: capacity, each stage and lab with the exact reason a lab is locked,
and the ticket board with accept, complete, fail, and abandon.

## The narrative rule

Do not connect with "you finished Lab 1, now do Lab 2". Connect with the question
the previous lab left open:

> You confirmed an SSH service. You have not established its authentication
> configuration. Determine whether the configuration creates an avoidable risk.

Unresolved questions are first-class:

```yaml
unresolved_questions:
  - id: q-credential-scope
    question: Where can the discovered application credential be used?
    created_by: linux-2-3-ssh-file-discovery
    status: open
    resolution_lab: linux-4-1-credential-pivot-attack
    required_evidence:
      - authorized_source
      - destination_asset
      - authentication_result
      - network_path
```

The campaign view shows **Known / Unknown / Disproved / Confirmed / Resolved**,
not "4 of 9 labs complete".

## Normalized output

Every lab produces a standard package: lab, attempt, campaign, learner, status,
artifacts (type, id, verification), competencies (id, level, independence,
evidence ids), state changes (entity, field, previous, new), and unresolved
questions.

The unresolved questions generate the next ticket.

## Tickets and capacity

The organization is the persistent state. The queue is tickets generated from
journey stages and unresolved questions. The learner is an analyst with finite
capacity.

- A ticket has type, priority, effort, required competencies, required artifacts,
  outputs, and decoys.
- Accepting a ticket reserves its capacity immediately.
- The platform refuses an acceptance beyond remaining capacity, and refuses a
  ticket above the learner's demonstrated competency even with time available.
- WIP is capped at two tickets.
- Abandoning releases capacity after a cooldown and records the decision.
- Failure consumes the capacity used.
- Completing a ticket requires accepted evidence, not a flag.
- The organization gains assets, findings, controls, and coverage; the learner
  gains a portfolio.

## Campaign API (7.2)

`/api/campaigns` is the learner's run of a campaign. Every route requires an
authenticated user; the cohort route requires course staff.

| Route | Purpose |
|---|---|
| `GET /api/campaigns` | catalogue: stages, labs, completion, persistent state |
| `GET /api/campaigns/{id}` | manifest plus my instance, if started |
| `POST /api/campaigns/{id}/start` | start or resume; one active run per learner |
| `GET /api/campaigns/{id}/instance` | state, artifacts, questions |
| `POST /api/campaigns/{id}/artifacts` | accept an artifact with optional lab, competency, evidence |
| `PUT /api/campaigns/{id}/state` | set one entity/field value |
| `POST /api/campaigns/{id}/questions` | record the question a lab leaves open |
| `POST /api/campaigns/{id}/questions/{qid}/resolve` | close it as resolved or abandoned |
| `GET /api/campaigns/{id}/labs/{slug}/access` | `allowed` plus every missing condition |
| `POST /api/campaigns/{id}/complete` | close the run once every competency is demonstrated |
| `GET /api/campaigns/{id}/cohort` | staff: one row per learner, counts only |

Journey metadata is excluded from the signed `lab_hash`: connecting a lab to a
campaign must not invalidate the competency review that judged it. Every other
line of `lab.yaml` and every other contract-bearing file stays covered.

Rules the server enforces:

- artifact types and state fields must exist in `journey-registry.yaml`;
- a source lab must be in the campaign, and evidence must belong to the learner;
- artifact payloads are capped at 8 KB — link evidence instead of copying it;
- completion requires every competency in the manifest's `completion` block;
- the cohort view returns counts and stage, never keystrokes, screens, or
  container state.

A lock is never explained as "locked": the access route returns the specific
artifact or competency still missing.

## Ticket board (7.3)

| Route | Purpose |
|---|---|
| `GET /api/campaigns/{id}/tickets` | capacity, available tickets with what each still needs, taken tickets |
| `GET /api/campaigns/{id}/capacity` | total, remaining, WIP, cooldown, pending refunds |
| `POST .../tickets/{key}/accept` | reserve effort now; competency is checked first |
| `POST .../tickets/{key}/complete` | requires the declared artifacts to be accepted |
| `POST .../tickets/{key}/fail` | closes the ticket and consumes its capacity |
| `POST .../tickets/{key}/abandon` | returns effort only after the cooldown |

Capacity is configuration in the campaign manifest (`capacity.total`,
`wip_limit`, `abandon_cooldown_hours`); tickets declare effort, competencies,
required artifacts, outputs, and decoys. The ledger is append-only: accept writes
a negative delta, abandon writes a positive delta with a future `effective_at`,
and the balance is always the sum of effective rows. A refusal names the real
obstacle in order: competency, then WIP, then capacity.

## Validation

`scripts/validate-journeys.py --check` fails CI when:

- a journey names an unknown campaign or stage, or is absent from its stage;
- an artifact type, competency, state field, or carry-forward path is unknown;
- two labs use the same sequence in a stage;
- the produce/consume graph contains a cycle.

The registry is `platform/backend/app/data/journey-registry.yaml`. Campaign
manifests live in `platform/backend/app/data/campaigns/`.

## Dependencies and rollout

- **6.5** supplies the artifact record, consent, retention, and research
  boundary this contract refers to.
- **7.1 contract** (this document) is implemented.
- **7.2 campaign state** persists accepted artifacts and evaluates unlocks; the
  data model and API are implemented, the UI is not.
- **7.3 tickets and capacity** adds the board and the capacity ledger; the data
  model and API are implemented, the UI is not.
- **7.4** converts the remaining Linux chain labs and wires the first defensive
  follow-up.

## Acceptance

- Standalone labs are unchanged.
- A connected lab declares prior evidence and produces normalized artifacts.
- Unlock conditions are evaluated server-side with a human-readable reason.
- Reset rebuilds infrastructure and preserves approved campaign/learner state.
- Invalid journey definitions fail CI.
- A learner cannot accept more work than capacity or competency allows.
