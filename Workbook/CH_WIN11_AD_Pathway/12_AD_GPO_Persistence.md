# Active Directory: GPO Abuse and SYSVOL Credential Exposure

**Track:** Windows | **Level:** 11 | **Time:** 110 minutes | **Difficulty:** advanced

## Scenario

Trailline's security team is reviewing Group Policy after a suspicious workstation configuration change. The synthetic snapshot contains GPO permissions, policy change events, and a SYSVOL excerpts bundle. Identify which GPO was abused for persistence, find the exposed Group Policy Preferences cpassword, recover the assessment marker, and recommend the cleanup and detection changes.

This is a safe, simulated directory. All names, GUIDs, and events are synthetic and served from the lab simulator at `sim:8080`; no real Windows domain is contacted.

## Your objectives

- Identify GPO write permissions and links that allow persistence.
- Recognise Group Policy Preferences cpassword exposure in SYSVOL.
- Correlate directory and policy-change events into a persistence timeline.
- Recommend GPO ACL, SYSVOL cleanup, and detection controls.
- Write an analyst finding that states impact, confidence, and residual risk.

## Background and approach

Use the simulator host shown in the RangeBox panel:

| Endpoint | Content |
|---|---|
| `/api/ad/gpos` | Group Policy Objects, links, permissions, and recent changes |
| `/api/ad/sysvol` | SYSVOL excerpt bundle including Groups.xml |
| `/api/ad/events` | Directory and policy-change audit events |
| `/api/evidence` | Evidence dossier record set |

## Guided tasks

### Step 1: Review GPO permissions

```bash
curl -s http://sim:8080/api/ad/gpos
```

Identify which GPO changed outside the normal change window and which non-tier-0 principal holds Write rights. Note the modified policy setting.

### Step 2: Inspect the SYSVOL excerpt

```bash
curl -s http://sim:8080/api/ad/sysvol
```

Locate the legacy Group Policy Preferences file that still contains cpassword material. Do not try to recover a real password; the value in this lab is explicitly synthetic.

### Step 3: Correlate the audit events

```bash
curl -s http://sim:8080/api/ad/events
```

Match the GPO object change with the SYSVOL file and the startup script or scheduled-task activity. Recover the evidence marker from the SYSVOL exposure record.

## Report questions

1. Which GPO was modified, by which principal, and through what permission?
2. Where is the cpassword exposure in SYSVOL, and what could an attacker do with it?
3. Which event would you alert on to catch this persistence step earlier?
4. What does the evidence not prove about whether the persistence ran on a host?

## Defensive takeaways and detection

- Remove non-tier-0 Write and Link rights from GPOs; restrict GPO editing to tier-0 administrators.
- Delete legacy Groups.xml and other cpassword files from SYSVOL and rotate affected passwords; cpassword is reversible.
- Prefer LAPS for local administrator passwords and gMSA for service accounts.
- Alert on 5136/5137 Group Policy Container changes, new startup scripts, and scheduled tasks outside approved change windows.
- State clearly that policy evidence does not prove host execution; confirm with endpoint telemetry.

## Submit the flag

Submit the evidence marker through the lab simulator and the flag box on the exercise page. No real domain or credential is used in this lab.
