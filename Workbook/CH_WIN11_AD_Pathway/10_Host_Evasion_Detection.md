# Host Evasion and Credential Theft Telemetry Triage

**Track:** Windows · **Level:** 11 · **Time:** 85 minutes · **Difficulty:** advanced

## Scenario

Trailline's incident-response team collected host telemetry after an attacker
used a deployment account to run scripts across `web01`, `dc01`, `ca01`,
`fs01`, and several workstations. The evidence bundle contains Sysmon process
and file events, Defender operational events, PowerShell script blocks, Windows
Security events, and the recovered loot manifest.

You are the detection engineer on shift. Read each telemetry stream, find the
renamed tools, the Defender exclusions, the credential-access activity, and the
directory and lateral-movement steps. Recover the assessment token from the
staged manifest, build a short timeline, and write the detection rules and
false-positive notes the team will deploy.

This is a safe, simulated target. All events are synthetic training data served
from the lab container; no endpoint is touched.

## Your objectives

- Correlate Sysmon, PowerShell, Defender, and Security events into a
  host-attack timeline.
- Identify renamed hack tools, Defender exclusions, LSASS and registry hive
  dumps, and NTDS IFM copies.
- Detect Kerberoasting, DCSync, admin-share mounts, WinRM, and SYSVOL
  cpassword searches from log evidence.
- Write Sigma or KQL detection rules for at least two of the observed host
  techniques.
- Recommend endpoint, identity, and logging controls that would have prevented
  or detected the attack earlier.

## Background and approach

The bundle has five endpoints on `http://soc-telemetry.lab:8080`:

| Endpoint | Content |
|---|---|
| `/events/sysmon` | Sysmon process-create, file-create, and tool-execution events |
| `/events/defender` | Defender exclusion and threat events |
| `/events/powershell` | PowerShell 4104 script-block logging |
| `/events/security` | Windows Security events (4688, 4624, 4769, 4662) |
| `/evidence/loot-manifest` | Staged manifest and recovered token |

Each event stream returns newline-delimited JSON. Pipe it through `grep` or
`python -m json.tool` to read it. A good timeline records time, host, event
source, process or account, and the ATT&CK technique.

## Walkthrough

### Step 1: Find the renamed tool

```bash
curl -s http://soc-telemetry.lab:8080/events/sysmon | grep -i 'mk2.exe'
```

The process ran from `C:\Windows\Temp` after a file-write event moved the
uploaded image `pp.jpg` into place. The rename lets the tool run from a
user-writable path.

### Step 2: Check Defender exclusions and credential dumps

```bash
curl -s http://soc-telemetry.lab:8080/events/defender | grep -i 'Add-MpPreference'
curl -s http://soc-telemetry.lab:8080/events/sysmon | grep -iE 'comsvcs.dll|reg.exe save|ntdsutil.exe'
```

Look for exclusion paths and processes, an LSASS dump through
`comsvcs.dll MiniDump`, registry hive saves, and an NTDS IFM copy.

### Step 3: Review PowerShell and Security telemetry

```bash
curl -s http://soc-telemetry.lab:8080/events/powershell | grep -iE 'cpassword|kubeconfig|job.ps1'
curl -s http://soc-telemetry.lab:8080/events/security | grep -iE '4769|4662|4624'
```

The Security stream shows a burst of 4769 service-ticket requests
(Kerberoasting), 4662 directory replication rights use (DCSync), and type 3
logons from `web01`. PowerShell shows the SYSVOL `cpassword` search and the
kubeconfig read.

### Step 4: Recover the assessment token

```bash
curl -s http://soc-telemetry.lab:8080/evidence/loot-manifest
```

The staged manifest contains the assessment token (`OCR{...}`).

### Step 5: Write the detection rules

Pick at least two techniques and write a rule for each (Sigma YAML or KQL).
Each rule needs a log source, a selection, a condition, a false-positive note,
and a triage decision. Good candidates:

- `Add-MpPreference` exclusion changes (Defender 5007) or a detected threat
  allowed by exclusion (1117);
- `comsvcs.dll MiniDump` or other LSASS access;
- `ntdsutil.exe ifm` or copies of `ntds.dit`;
- a 4769 burst for multiple service accounts in one minute;
- 4662 with `DS-Replication-Get-Changes` from a non-DC account;
- `net use` admin shares or WinRM from a web server.

## Defensive takeaways and detection

- **Protect the security tooling:** treat Defender exclusion changes and
  security-tool tampering as high-severity alerts.
- **Block user-writable execution:** use AppLocker or WDAC to stop renamed
  binaries from running out of `Temp`, and restrict write access to those
  directories.
- **Watch credential access:** alert on LSASS memory access, registry hive
  dumps, NTDS IFM copies, Kerberoasting bursts, and DCSync replication rights
  from non-domain-controller accounts.
- **Close lateral and configuration paths:** remove `cpassword` from SYSVOL,
  stop using domain-wide admin shares from web servers, restrict WinRM to
  administration hosts, and forward all of these logs to a central SIEM.

## Report questions

1. Which events show the attacker renamed a tool before running it, and what
   made the rename possible?
2. Which log source best proves credential access on the domain controller, and
   what does each source not prove on its own?
3. What does the evidence not prove about how the attacker got domain
   administrator rights?
4. Which three endpoint and identity controls would have broken the chain
   before the DCSync step?
5. What detection rule would you deploy first, and what false positives must it
   handle?

## Submit the flag

Enter the `OCR{...}` value recovered from the loot manifest into the exercise
flag box, and submit your timeline and two detection rules with
false-positive notes and triage decisions.
