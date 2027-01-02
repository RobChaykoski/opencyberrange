# Active Directory: Trust Boundaries and SIDHistory Abuse

**Track:** Windows | **Level:** 11 | **Time:** 120 minutes | **Difficulty:** advanced

## Scenario

Trailline's identity team is reviewing a forest trust after an acquisition. The synthetic directory snapshot shows the trust object, migrated accounts, and directory audit events. Enumerate the trust and its SID filtering state, find the account whose SIDHistory includes a privileged domain SID, recover the assessment marker from the evidence bundle, and write the remediation note.

This is a safe, simulated directory. All names, SIDs, and events are synthetic and served from the lab simulator at `sim:8080`; no real Windows domain is contacted.

## Your objectives

- Enumerate a forest trust and identify its SID filtering configuration.
- Identify an account whose SIDHistory carries a privileged domain SID.
- Explain how SIDHistory preserves access across a trust boundary.
- Recommend SID filtering, trust tiering, and audit controls for trust migration accounts.
- Write an analyst finding that separates directory evidence from inference.

## Background and approach

Use the simulator host shown in the RangeBox panel:

| Endpoint | Content |
|---|---|
| `/api/ad/trusts` | Trust object attributes, direction, and SID filtering settings |
| `/api/ad/identities` | Synthetic user records including SIDHistory values |
| `/api/ad/events` | Directory audit events for SIDHistory and trust changes |
| `/api/evidence` | Evidence dossier record set |

## Guided tasks

### Step 1: Enumerate the trust

```bash
curl -s http://sim:8080/api/ad/trusts
```

Record the trust name, direction, type, SID filtering state, and whether quarantine is enabled.

### Step 2: Compare migrated accounts

```bash
curl -s http://sim:8080/api/ad/identities
```

Look for an enabled account whose `sid_history` contains a privileged RID from the partner domain. Explain why a migrated account can retain access across the trust while the old domain is still trusted.

### Step 3: Correlate the directory events

```bash
curl -s http://sim:8080/api/ad/events
```

Match the SIDHistory addition and trust change events to the same account and timeframe. Read the synthetic remediation note and recover the evidence marker from the identity record that proves the SIDHistory exposure.

## Report questions

1. Which trust connects the two forests, and is SID filtering enforced on it?
2. Which account carries a privileged SID in SIDHistory, and what evidence proves it?
3. What does SIDHistory in the directory snapshot not prove about a live logon?
4. Which control would have blocked or detected this path before escalation?

## Defensive takeaways and detection

- Treat every forest and external trust as a privilege boundary.
- Enforce SID filtering and quarantine on external and forest trusts where migration does not require an exception.
- Keep trust administration in the tier-0 model and review trust properties regularly.
- Remove or document SIDHistory on migration accounts after cutover.
- Alert on 4765/4766 SIDHistory events and 5136 changes to trust objects.

## Submit the flag

Submit the evidence marker through the lab simulator and the flag box on the exercise page. No real domain or credential is used in this lab.
