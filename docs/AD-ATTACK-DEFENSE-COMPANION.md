# AD-Attack-Defense companion map

Status: **external reference map** (January 2027). This page records how the
OpenCyberRange Active Directory pathway uses the topic structure of
[`infosecn1nja/AD-Attack-Defense`](https://github.com/infosecn1nja/AD-Attack-Defense)
as an authoring reference. The repository is a single README that links to
public articles and tools; no text, link list, or code from it is copied into
this repository or into learner content.

## Licence and handling

The upstream repository declares **no licence** (`LICENSE` file absent, GitHub
licence metadata `null`). Under default copyright it is **all rights reserved**,
so OpenCyberRange treats it as **link-only**:

- cite the repository URL when instructors want the original reading list;
- do not mirror the README, copy its descriptions, or paste its link list into
  the Workbook or a lab;
- all lab scenarios, fixtures, hints, and workbook pages are original synthetic
  content written for OpenCyberRange;
- concepts (trusts, SIDHistory, GPO abuse, SYSVOL exposure, Kerberoasting,
  ACLs, delegation, AD CS, DCSync) are standard public ATT&CK techniques and
  are referenced by ATT&CK ID and original wording.

## Topic map to OpenCyberRange

| AD-Attack-Defense theme | ATT&CK techniques | OpenCyberRange labs and modules |
|---|---|---|
| Discovery: domain, user, group, computer, SPN, trust, and data mining | T1087.002, T1069.002, T1018, T1482 | `windows-11-1-ad-domain-enumeration` (AD-02); `windows-11-11-ad-trust-sidhistory` (AD-02) |
| Kerberoasting and AS-REP roasting / password spraying | T1558.003, T1558.004, T1110.002, T1110.003 | `windows-11-2-kerberoasting`, `windows-11-3-asrep-spray` (AD-03, AD-04) |
| ACL, DACL, and object-control abuse | T1222.001, T1098, T1484 | `windows-11-4-acl-dacl-abuse` (AD-05) |
| Delegation abuse | T1558.001, T1134.001, T1550.003 | `windows-11-5-delegation-abuse` (AD-06) |
| AD CS and certificate template abuse | T1649, T1553.004, T1078.002 | `windows-11-6-adcs-abuse` (AD-07) |
| Credential dumping, DCSync, Golden/Silver tickets | T1003.006, T1558.001, T1558.002 | `windows-11-7-dcsync-tickets` (AD-08) |
| SYSVOL / Group Policy Preferences credentials and GPO persistence | T1484.001, T1552.006, T1053.005 | `windows-11-12-ad-gpo-persistence` (AD-09); `windows-11-10-host-evasion-detection` (AD-02/AD-09 evidence triage) |
| Host evasion, renamed tools, Defender exclusions, credential theft telemetry | T1562.001, T1003.001, T1003.003 | `windows-11-10-host-evasion-detection` (AD-02/AD-09 telemetry) |
| GPO, LAPS, gMSA, and tiered administration defence | T1484.001, T1556 | `windows-11-8-gpo-laps-defence`, `windows-11-12-ad-gpo-persistence` (AD-09) |
| Trust-boundary hardening and SID filtering | T1134.005, T1482, T1078.002 | `windows-11-11-ad-trust-sidhistory` (AD-02) |
| Full kill-chain reporting and remediation | multiple | `windows-11-9-ad-capstone` (AD-10) |

## New labs added in January 2027

Both are offline synthetic case simulators using the shared simulator image and
have no real domain, credential, or Windows host:

1. **`windows-11-11-ad-trust-sidhistory`** — forest trust with SID filtering
   disabled, a migration account with a privileged SID in SIDHistory, and
   directory events 4765/4766/5136. Learners recover the marker
   `sidhistory_injected`, map the trust boundary, and write the remediation.
2. **`windows-11-12-ad-gpo-persistence`** — Workstation Baseline GPO with
   non-tier-0 Write rights, a legacy SYSVOL Groups.xml cpassword excerpt, and
   GPO/startup events. Learners recover the marker `cpassword`, connect GPO
   modification to persistence, and recommend ACL, SYSVOL, LAPS/gMSA, and
   detection changes.

The pathway module lists in `platform/backend/app/data/ad-pathway.yaml` include
both labs under AD-02 and AD-09 respectively, and
`platform/backend/tests/test_ad_pathway.py` continues to enforce the ten-module
order, weights, prerequisites, and topic coverage.

## Gaps still not covered by authored labs

These AD-Attack-Defense themes remain reference-only or future authoring
candidates; do not claim they are covered:

- NTLM coercion and relay chains (PetitPotam/EFSRPC, AD CS HTTP enrollment,
  SMB signing gaps);
- sAMAccountName spoofing / noPac-class vulnerabilities and Zerologon-class
  patched CVE history;
- ADIDNS poisoning, AdminSDHolder/SIDHistory persistence beyond the trust lab,
  and ADFS/AD Connect federation attacks;
- a live Windows/Samba AD domain controller; existing and new labs remain
  synthetic simulations and the pathway safety section requires an approved
  disposable domain for any live Windows evaluation media.

## Safety

Follow the pathway's data policy: synthetic-only domain data, no real domain
trust, no real credentials, no internet egress, and reset between learners. A
marker or directory snapshot is evidence for a report question, never
permission to test a real directory.
