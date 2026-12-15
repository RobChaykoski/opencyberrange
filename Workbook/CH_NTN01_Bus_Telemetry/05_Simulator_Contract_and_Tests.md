# Simulator Contract and Acceptance Tests (Implementation Specification)

**Status:** Proposed additions, not verified existing endpoints. Existing documented endpoints: `GET /telemetry`, `GET /ground/notes`, `POST /command`.

## Existing compatibility requirements
- `GET /telemetry`: JSON array of `{ts, subsystem, field, value, unit}`; timestamp is ISO 8601 UTC or documented numeric epoch; stable unit conventions; chronological order not assumed.
- `GET /ground/notes`: plain text or JSON describing the stated command policy.
- `POST /command`: JSON request containing `command` and `mode`; return explicit acceptance/rejection and a correlation identifier.
- Retain a deliberately vulnerable profile for Exercise 1.1, isolated from the hardened profile.

## Proposed new API (versioned training simulator)
| Method/path | Purpose | Required response |
|---|---|---|
| `GET /api/v1/state` | Independent mode check | `mode`, `state_version`, `observed_at` |
| `POST /api/v1/reset` | Restore deterministic lab fixture; instructor or lab-scoped only | `fixture_id`, `state_version` |
| `GET /api/v1/fixtures` | Training-only signed and negative command examples | Fixture IDs and test payloads, never real keys |
| `POST /api/v1/secure-command` | Validate signed command envelope | `accepted`, `reason_code`, `command_id`, `state_version`, `audit_id` |
| `GET /api/v1/audit?command_id=...` | Correlate command outcomes | Timestamp, decision, principal, reason, state version |

## Validation rules
- Reject unsigned commands, unknown principals, invalid signatures, unauthorized operations, expired commands, reused command IDs/sequences and prohibited transitions.
- Authenticate the complete security-relevant command envelope, including principal, target, mode, command ID, sequence and validity interval.
- Store anti-replay state durably across gateway restart; define reset semantics so lab resets do not silently invalidate the test.
- Audit both accepted and rejected commands with no secrets or raw credentials.
- State transitions must be observable through `/api/v1/state`, independent of the command response.
- A rejection must leave mode and state version unchanged (apart from audit-only metadata).
- Provide a configurable clock-drift tolerance and document whether a sequence counter or timestamp is authoritative.

## Acceptance tests
| ID | Setup and action | Pass condition |
|---|---|---|
| NTS-T01 | Fetch telemetry twice under same seed | Identical seeded telemetry fixture; valid schema |
| NTS-T02 | Query baseline state, send vulnerable unauthenticated mode change | Vulnerable profile behavior documented; state independently observable |
| NTS-T03 | Send unsigned request to secure endpoint | Rejected; no state change |
| NTS-T04 | Send authorized signed command | Accepted once; state and audit updated |
| NTS-T05 | Replay identical command | Rejected; state unchanged |
| NTS-T06 | Modify signed mode | Signature/integrity rejection |
| NTS-T07 | Submit valid signature with insufficient role | Authorization rejection |
| NTS-T08 | Submit expired command | Freshness rejection |
| NTS-T09 | Submit prohibited transition | Safety interlock rejection |
| NTS-T10 | Restart gateway then replay accepted command | Still rejected |
| NTS-T11 | Reset lab fixture | Documented deterministic baseline restored |
| NTS-T12 | Examine audit and logs | Correlation present; no secret material |
| NTS-T13 | Initial mode already `safe` | Exercise detects no-op and does not misgrade transition |
| NTS-T14 | Missing/corrupt telemetry and short series | Learner scripts fail gracefully; no false diagnosis |

## Release gates
**Must pass before learner pilot:** NTS-T01–T03, T11, T13–T14, plus both documented browser/terminal paths and accessibility checks. **Before Exercise 1.2 is advertised as hands-on:** T04–T12 must pass. Record environment, build SHA, seed, tester, observed result and defect ticket for each test.

## Non-goals
This HTTP teaching API is not a CCSDS frame encoder, a flight-qualified command system, or a certification test. Do not market it as such.
