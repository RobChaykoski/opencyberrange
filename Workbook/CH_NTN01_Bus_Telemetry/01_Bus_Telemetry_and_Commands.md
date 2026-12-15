# Exercise 1.1: Telemetry Triage and Unauthenticated Commands

**Time:** 75–90 minutes | **Mode:** Guided investigation | **Assessment:** Triage note, not flag

## Mission
Orbital Relay's housekeeping stream suggests one reaction wheel is behaving differently. Separately, the ground policy says commands must be authenticated and replay-resistant. Investigate both observations independently. Do not assume the telemetry anomaly was caused by the security defect.

## Success criteria
- Identify the suspicious wheel and cite at least two fields with timestamps.
- Present at least one plausible competing explanation (e.g., frozen sensor versus wheel fault).
- Capture command request, response and independently observed mode before/after; if mode verification is unavailable, state that the test is inconclusive.
- Propose controls, their limits and a validation test.

## Setup
1. Launch the isolated simulator and note the host shown in the lab panel.
2. In the RangeBox terminal set `BUS_HOST` to that hostname, **without** scheme or port:

```bash
export BUS_HOST='identity-from-lab-panel'
export BASE="http://${BUS_HOST}:8080"
curl --fail-with-body --show-error --silent "$BASE/telemetry" -o telemetry.json
python3 -m json.tool telemetry.json >/dev/null
```

Replace `identity-from-lab-panel` with the actual bus host. The endpoint `/telemetry` is documented in the supplied exercise. If the response is not a JSON array, stop and record the discrepancy.

## Task 1: Establish a baseline
Inspect the first three records, count samples, identify the observation interval and list available `(subsystem, field, unit)` combinations. A record is expected to contain `ts`, `subsystem`, `field`, `value`, `unit`.

```bash
python3 - <<'PY'
import json
from collections import Counter
rows=json.load(open('telemetry.json'))
print('rows:',len(rows))
print('first:',rows[:3])
print('measurements:',Counter((r['subsystem'],r['field'],r.get('unit')) for r in rows))
PY
```

Record timestamp format and any gaps. **Do not** treat row order as chronological without checking.

## Task 2: Compare wheel behavior
The following uses timestamp ordering and guards against empty series. It compares population standard deviation across two halves; this is a screening method, not proof of mechanical failure.

```bash
python3 - <<'PY'
import json,statistics
rows=json.load(open('telemetry.json'))
for sub in ('rw1','rw2','rw3'):
    v=sorted((r for r in rows if r.get('subsystem')==sub and r.get('field')=='speed_rpm'),key=lambda r:str(r['ts']))
    if len(v)<4:
        print(sub,'insufficient speed samples');continue
    h=len(v)//2
    a=[float(r['value']) for r in v[:h]]
    b=[float(r['value']) for r in v[h:]]
    print(sub,'n=',len(v),'early_sd=',round(statistics.pstdev(a),2),'late_sd=',round(statistics.pstdev(b),2),'late_mean=',round(statistics.mean(b),2),'first_ts=',v[0]['ts'],'last_ts=',v[-1]['ts'])
PY
```

**Analysis:** Which wheel changed? Is the wheel near zero, steady at a nonzero speed, or merely reporting a repeated value? Find corroboration in attitude error and heater duty if present. If the stream lacks a commanded-speed reference, say that mechanical failure cannot be conclusively distinguished from sensor failure.

## Task 3: Compare policy to behavior
Read the ground notes:

```bash
curl --show-error --silent "$BASE/ground/notes"
```

Before sending a command, inspect the latest telemetry for any `mode` field. Record its timestamp and value. If no mode field or status endpoint exists, mark **state verification unavailable** and do not claim a successful transition.

Submit one **simulated** unauthenticated command:

```bash
curl --show-error --silent -i -X POST "$BASE/command" \
  -H 'Content-Type: application/json' \
  -d '{"command":"set_mode","mode":"safe"}'
```

Re-fetch telemetry and record any new mode observation. If already in `safe`, a successful response does **not** establish a state change; repeat once with `nominal` so the test has an observable transition. If telemetry is a fixed snapshot, it may not show mutable command state. Distinguish these cases in your report.

## Task 4: Recommend a layered fix
Address each independently:
- **Authentication/integrity:** Verify the command source and protect command content against alteration.
- **Authorization:** Permit only approved principals to perform `set_mode` for permitted modes.
- **Freshness/anti-replay:** Bind command identity, sequence/nonce and validity period to the authenticated command; reject reuse.
- **Safety:** Apply transition preconditions, rate limits, audit events and safe handling of rejected commands.

Explain why a bearer credential alone can be stolen and replayed; why a nonce without authenticated binding can be changed; and why monitoring alone cannot prevent a command.

## Submission template
1. **System and observation window:** host alias, timestamps, data quality.
2. **Telemetry evidence:** suspicious wheel, two independent measurements, exact timestamps/values.
3. **Competing hypothesis:** explanation and evidence needed to distinguish it.
4. **Command evidence:** policy, initial mode, request, HTTP response, observed mode, limitations.
5. **Risk and priority:** immediate operational risk versus security exposure; justify order.
6. **Remediation and verification:** controls, test that should fail, test that should pass.

## Hints (use only if needed)
1. Look for a wheel whose late-window variability differs markedly from its peers.
2. Correlation with attitude error is more persuasive than speed alone.
3. HTTP 200 is not proof of a physical or simulated state transition.
