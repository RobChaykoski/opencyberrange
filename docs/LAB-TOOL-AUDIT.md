# Lab tool audit

A lab's `tools:` list is a contract with the learner: the workbook may use
those tools, and the desktop image must provide them. This audit compares the
two and records what was fixed.

- Inventory: `python scripts/audit-lab-tools.py`
- Image check: `python scripts/audit-lab-tools.py --image opencyberrange/rangebox:full`
- CI-safe check: add `--check` (fails on a declared binary the image lacks)

## Inventory (2026-11-30)

> Dated snapshot: the catalogue has since grown to 312 labs. Rerun
> `python scripts/audit-lab-tools.py` for current tool-metadata coverage.

| Measure | Value |
|---|---|
| Labs | 223 |
| Labs with tools (lab.yaml or central file) | 154 |
| Labs with no tools metadata | 69 |
| Declared in `lab.yaml` | 71 |
| Backfilled in `lab-tools.yaml` | 83 |
| Unique declared tools | 46 |

Declared tools by frequency: `browser` 42, `terminal` 37, `curl` 28,
`rangebox` 20, `python3` 14, `kali` 9, `strings` 8, `msfconsole` 8, `tshark` 6,
`cyberchef` 6, `wireshark` 5, `nmap` 5, `file` 5, `grep` 4, `java` 4, `nc` 3,
`phone` 3, `mbpoll` 3, then single-lab tools including `volatility3`,
`clamscan`, `ghidra`, `oletools`, `exiv2`, `snap7`, `zsteg`, `arkime`, `zap`.

Coverage by track: Beginning Cybersecurity 18/46, OSINT 10/30, Malware 8/40,
Metasploit 8/8, Software Security 6/14, AI 5/11, OT 5/17, Identity 4/12,
Forensics 3/12, Network 2/10, Web 2/7.

## What the audit found

### 1. Metasploit labs had no Metasploit

All eight Metasploit labs declare `msfconsole`. The default desktop image was
`opencyberrange/rangebox:lite`, which does not contain it; the `full` stage did,
but nothing selected it. The default is now `opencyberrange/rangebox:full`
(Kali + Metasploit), the install, upgrade, and verification scripts build and
check it, and `lite` remains available for constrained hosts via
`RANGEBOX_IMAGE`.

### 2. Declared tools missing from the image

| Tool | Labs | Fix |
|---|---|---|
| `mbpoll` | 3 (OT Modbus) | installed |
| `java` | 4 (Karate) | `default-jre-headless` installed |
| `clamscan` | 1 (malware triage) | `clamav` installed |
| `ghidra` | 1 (static reversing) | `ghidra` installed |
| `exiv2` | 1 (EXIF metadata) | `exiv2` installed |
| `snap7` | 1 (S7comm) | `python-snap7` installed from PyPI (Kali dropped `python3-snap7` from apt) |
| `oletools` | 1 (malicious document) | installed from PyPI |

These additions are in the shared `lite` layer, so `full` inherits them.

### 3. Surfaces, not binaries

`browser`, `terminal`, `rangebox`, `kali`, `phone`, and `cyberchef` describe the
desktop or a platform surface. `zap` is the platform scan planner
(`/tools/zap-scan/`), and `arkime` is a target service opened in the browser.
They are reported but not checked against the image.

### 4. Metadata is incomplete

The Windows and Linux tracks were backfilled from the commands in their
workbook pages, so coverage is now **154 of 223 labs**. The remaining 69 are
mostly Beginning Cybersecurity, OSINT, Malware, and AI pages that do not yet list enough
command evidence for an automatic proposal; they are recorded in
`docs/lab-tools-baseline.txt`.

`audit-lab-tools.py --check-metadata` fails when a lab has neither a
`lab.yaml` list nor a central entry, and reports baseline entries that have been
retired. CI runs it, so the number can only move down.

The central file exists because `lab.yaml` is covered by the signed
`lab_hash`: writing metadata there would stale every competency review on the
edited labs. `lab_tools.tools_for_slug()` prefers the lab's own list and falls
back to the central file.

## Using the metadata for analytics

The script exposes the inventory as JSON, including `labs_by_tool`, so tool
demand can be joined to lab sessions, completions, and support reports:

```bash
python scripts/audit-lab-tools.py --json > /tmp/lab-tools.json
```

Useful measures: labs per tool, tool demand per track, tracks with thin
metadata coverage, and declared tools the image does not provide. Those four
answer "what must the desktop carry?" and "where is the metadata lying?".

## Release 5.65.102 changes

- Fixed shell quoting in `audit-lab-tools.py` for multi-argument probe
  commands, so `python3 -c 'import snap7'` and `python3 -c 'import oletools'`
  now run correctly; `opencyberrange/rangebox:full` reports **0 missing**.
- Malware-track labs default to REMnux, OT/S7comm/Modbus/Metasploit labs to
  Kali, and the launch default always matches the panel's desktop label.
- `lab_harness.py` now injects `/dev/kvm` for KVM-preferred labs and handles
  stateful repeat solves and unlisted listeners.

## Release 5.63.7 changes

- RangeBox default is `full`; `lite` stays for constrained hosts.
- `mbpoll`, `default-jre-headless`, `clamav`, `exiv2`, `ghidra`,
  `python-snap7` (PyPI; originally the `python3-snap7` apt package), and
  `oletools` added to the shared image layer.
- Evidence notebook gained a visible **Back to exercise** control and Esc.
- `scripts/audit-lab-tools.py` and this report added.
