# Design review — 29 November 2026

A review of the decisions taken across Release 6.5 and 7.x, what still holds,
and what the last two days taught us. Each entry says what we decided, why, the
state today, and the lesson that should change how the next slice is built.

## 1. Release model

**Decision:** one platform version (`5.63.0` next), signed tag only, supply-chain
lock, no ad-hoc host edits.

**Still right.** The lock and tag have caught real defects (stale hashes,
unsigned manifests) and the deployment path is reproducible. The only friction
is that nothing since `5.62.0` is deployed, so production keeps drifting from
`main`; a release should follow every merged slice that changes runtime
behaviour.

**Lesson:** treat the deploy as part of the slice, not a later event. A
week of merged work with no deploy makes every "is it fixed?" question
ambiguous.

## 2. Evidence record (6.5)

**Decision:** every artifact answers origin, verification, sensitivity,
retention, and destination; append-only.

**Still right.** It is what makes the later claims auditable: an export can be
traced to a record and a hash, and disposal can be reasoned about without
guessing.

**Lesson:** the five questions were designed per artifact, but the export is per
**course and purpose**. Adding `course_id` and `data_mode` to the record early
would have avoided a migration and made the export filter simpler.

## 3. Course data contract and learner consent (6.5)

**Decision:** per-course contract version, modes A/B/C, learner consent with
optional purposes; a mode the course cannot support is stated with its
consequence, never silently degraded.

**Still right, and now enforced.** The export endpoint refuses a purpose the
learner has not granted and names it; the course screen shows the consequence
for an unsupported mode.

**Lesson:** the consent record must be consulted at the **point of use**, not at
enrolment. The first version stored consent but nothing read it, which is how a
policy becomes a promise with no mechanism. Any future "we record X" change
should ship with the read path and a test that the refusal happens.

## 4. Research and clean room (6.5 → 6.6)

**Decision:** research is per request, approved by the institution per course
and by each learner; default to a clean room; fields are named and exclusions
are enforced.

**Refined this week:** the clean room is **local by default** (request-scoped
dataset, `0600`, deleted on close or expiry) with an **explicit, HMAC-signed
share** to an external enclave. Container isolation is deferred to 6.6.1.

**Lesson:** "clean room" must not be a label for "a table with a filter". The
local implementation is honest about what it is (a private file and a session
record), and the doc says what is not yet isolated. That honesty is the design,
not a caveat.

## 5. Connected journeys (7.1–7.4)

**Decision:** labs declare consumes/produces; campaign state persists; a lock
explains what is missing; tickets are capacity- and competency-gated; the chain
ends in a defence step.

**Still right, with one correction:** the first campaign claimed a narrative
before the runtime supported it. The unlock reasons and the ticket refusals now
make the design testable, and the defensive follow-up gives the chain a real end
(control change, not a flag).

**Lesson:** narrative order must come from **evidence conditions**, not stage
position. Stages are presentation; the artifact graph is the contract.

## 6. Competency contracts and `lab_hash`

**Decision (new):** the top-level `journey` block is excluded from the signed
`lab_hash`; everything else in `lab.yaml` stays covered.

**Why:** a competency review attests how a lab is judged, not how the platform
routes learners. Adding a journey block staled 16 signatures for an
assessment-irrelevant change.

**Verified:** recomputing the hash at the pre-journey commits matches today for
all 19 connected labs, so no re-attestation was needed.

**Lesson:** separate **assessment content** from **platform wiring** in every
signed digest, and prove the rule against history before changing it.

**Decision (new):** a submitted competency set must match the server's contract
for that slug (`contract_review_contract_mismatch`).

**Why:** production accepted a signature for `linux-1-1` carrying
`linux-2-1`'s competencies. The audit found exactly one such record.

**Lesson:** never trust the client's copy of a signed object. Compare it with
the server's, and name the difference when refusing.

## 7. Topology enforcement

**Decision:** contract gate first (`check-lab-topology.py`), then a harness with
a **denial probe from the student bridge** and **positive probes from tier
networks**; convert labs one at a time.

**Done:** `linux-4-3-three-hop-pivot` and `linux-4-1-credential-pivot-attack`
enforced and verified on development (5/5 and 4/4; pivots succeed, the student
bridge is blocked).

**Refined:** `linux-9-1` and `linux-5-5` were declared both direct **and**
internal; their metadata now matches what the learner faces (exposure), and the
capstones/midterms are recorded as a planned chain revision. The midterms are
explicitly deferred so no learner sits a different exam mid-cycle.

**Lesson:** enforcement must not invert a lesson. A lab about an exposed
database is not improved by forcing a pivot. The audit should distinguish
"claim we cannot enforce" from "claim that is wrong".

## 8. Wiki origin (2.6.5 deployment reality)

**Decision (new):** the workbook is **same-origin** under `/wiki/` through the
proxy; a split is opt-in, a **certified hostname**, and never an automatically
advertised `:8443`.

**Why:** the frontend advertised `https://<host>:8443` whenever `wiki_origin`
was empty. On the proxied deployment that port bypassed the proxy and served the
container's self-signed certificate; with HSTS the browser refused and offered
no bypass. `<platform-host>:8443` was unusable.

**Lesson:** never invent a browser-facing origin the operator did not certify.
Same-origin is the only choice that survives IP access, LAN names, proxies, and
self-signed hosts. A second origin is a deliberate deployment decision with a
certificate, not a default.

**Also learned:** a second DNS name on the proxy is reserved for the OpenGRC
test install. It is intentional and must not be removed; it needs its own
certificate and a working virtual host before it is advertised.

## 9. Operations and testing

- **DB-backed tests skipped locally** made the campaign API look green while CI
  found two real failures. Running the suite against a temporary SQLite database
  closed the gap for this developer; CI remains the authority.
- **The i18n budget** is a real gate: a new view must record its strings
  explicitly. That is acceptable while there is no catalogue, but the next UI
  slice should start moving strings rather than growing the baseline.
- **The security delta review** blocks credential-like literals in tests; it
  caught a leftover constant. Good.
- **Proxy ownership:** the wiki must be served by the same proxy and certificate
  as the SPA. Publishing extra ports from the container is how the HSTS failure
  happened.

## 10. Open items and their owners

| Item | State |
|---|---|
| Release `5.63.0` + dev/prod deploy | pending; dev DB backup taken |
| Clean room PR (#160) | in CI |
| Signature guard PR (#161) | in CI |
| Re-sign `linux-1-1` after #161 deploys | you |
| Re-attest `4-3`, `4-1`, `9-1`, `5-5` | you |
| Keep the OpenGRC test DNS name, certify its virtual host | ops |
| Capstone/midterm chain revision | scheduled with the exam cycle |
| Instructor GPG signing for exports | next 6.5 slice |
| Container-isolated clean room | 6.6.1 |
