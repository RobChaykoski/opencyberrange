# Instructor Guide: NTS01

## Preparation (30 minutes)
- Confirm lab DNS/host, `/telemetry`, `/ground/notes`, `/command`, response schemas and reset method.
- Check `curl`, Python 3 and student access in RangeBox; run commands from a clean instance.
- Verify whether telemetry is a static snapshot or reflects command state. If static, supply a separate documented status endpoint before grading a transition claim.
- Test Exercise 1.2 only after the simulator extension passes acceptance tests. Until then, teach it as a tabletop design review.
- Keep an instructor-only fixture manifest with actual failing wheel, seed, expected corroborating fields, baseline mode and policy version. **Do not assume `rw2` or any other wheel without inspecting data.**

## Teaching flow
1. Warm-up: show a single JSON row and ask what can and cannot be concluded.
2. Guided discovery: allow 15 minutes of independent telemetry exploration before suggesting standard deviation.
3. Peer challenge: each learner must provide an alternative explanation and what measurement would falsify it.
4. Command demonstration: emphasize policy versus implementation and acceptance versus execution.
5. Remediation: compare bearer credentials, signed envelopes, authorization and anti-replay; introduce safe operations.
6. Debrief: discuss how spacecraft constraints (latency, intermittent links, resets, clock drift) change control design.

## Scoring rubric (100 points)
| Dimension | Points | Full-credit evidence |
|---|---:|---|
| Telemetry interpretation | 25 | Correct ordering, two corroborating fields, timestamps and uncertainty |
| Command evidence | 20 | Policy, request/response, baseline and verified outcome or honest limitation |
| Security reasoning | 20 | Clear trust boundary, authn/authz/integrity/replay distinctions |
| Remediation and validation | 20 | Layered controls, negative/positive tests and operational safety |
| Reporting | 15 | Concise, reproducible, audience-appropriate, no unsupported certainty |

**Pass recommendation:** 70/100 overall **and** at least 10/20 in command evidence and 10/20 in security reasoning. These are proposed local course thresholds, not an external standard.

## Misconceptions to probe
- 'Flat wheel speed proves a stopped wheel' (could be sensor freeze or stable speed).
- 'HTTP 200 proves the bus changed mode' (may only indicate gateway acceptance).
- 'Signed commands cannot be replayed' (signature authenticates bytes, not freshness).
- 'A nonce by itself prevents replay' (must be authenticated and tracked).
- 'Ground authentication makes every command safe' (operational interlocks remain necessary).

## Accessibility and inclusion
- Provide keyboard-friendly command path and a readable JSON excerpt; avoid requiring color interpretation.
- Permit a tabular summary instead of a plot; assess reasoning rather than graph production.
- Allow additional time for unfamiliar terminal use and provide progressive hints without penalty.

## Instructor-only answer guidance
The specific failed wheel and values must come from the deployed fixture. The command finding is established only if the service violates the documented policy and the observed state/result supports it. Award credit for a carefully qualified inconclusive result when the simulator lacks independent state evidence.
