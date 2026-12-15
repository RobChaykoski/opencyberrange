# Exercise 1.2: Command Trust, Authorization and Replay

**Time:** 50–70 minutes | **Status:** Requires simulator extension (see `05_Simulator_Contract_and_Tests.md`)

## Scenario
Engineering proposes a hardened command gateway. You are asked to validate that it rejects unauthenticated, altered, unauthorized, expired and replayed commands without disrupting legitimate operations. Work only with the simulator's training identities and test fixtures.

## Outcomes
Distinguish authentication, integrity, authorization, freshness, anti-replay and safety interlocks using direct observations.

## Model
A training command envelope includes `command_id`, `issued_at`, `expires_at`, `sequence`, `principal`, `command`, `mode` and `signature`. The simulator validates an authenticated representation of all security-relevant fields. For a production system, key management, time synchronization and recovery after resets are design requirements. This teaching envelope is **not** a CCSDS wire-format implementation.

## Procedure
1. Reset to a known simulator state; record state version and gateway policy revision.
2. Obtain **training-only** signed command fixtures from the lab interface (do not use real credentials).
3. Submit the valid authorized fixture; record result, state version and audit event.
4. Resubmit the *identical* fixture. It must be rejected as replay without changing state.
5. Change `mode` without generating a new signature. It must be rejected for integrity failure.
6. Submit a correctly signed fixture from a principal lacking permission for `set_mode`. It must be rejected for authorization failure.
7. Submit an expired signed fixture. It must be rejected for freshness failure.
8. Submit a valid command that violates a configured operational interlock. It must be rejected safely.
9. Check that each rejection is logged without disclosing credentials or signing secrets.

## Evidence matrix
| Case | Expected | Observed status | State changed? | Audit correlation ID |
|---|---|---|---|---|
| Valid and authorized | Accept once | | | |
| Exact replay | Reject | | | |
| Modified payload | Reject | | | |
| Unauthorized principal | Reject | | | |
| Expired command | Reject | | | |
| Unsafe transition | Reject | | | |

## Analysis questions
- Why does command signing not automatically prevent replay?
- How should sequence tracking survive gateway restarts? What happens if clocks drift?
- Why must a safety interlock be enforced separately from identity authorization?
- What is the difference between a gateway accepting a command and the bus confirming execution?
- Which logs support investigation without leaking secrets?

## Deliverable
Submit the completed evidence matrix, a short risk-based remediation recommendation and one regression test for each failure class. If the extension is not implemented, use the matrix as a design-review exercise and label all expected outcomes **not executed**.
