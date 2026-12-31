# Ready-labs content pack — December 2026

Status: **integrated into the catalogue.** Every lab in this pack has a
`platform/labs/<Track>/<slug>/` definition, deterministic simulator fixture,
tester manifest, competency contract, workbook page, and catalogue metadata.
The source markdown keeps the original review notes with flag values replaced
by `<flag_n>` placeholders; the graded flags live only in the lab definitions
and the signed runtime data.

| Batch | File | Labs |
|---|---|---:|
| Detection-engineering pathway | [01-detection-pathway.md](01-detection-pathway.md) | 7 |
| Non-terrestrial (Space) track | [02-space-ntn.md](02-space-ntn.md) | 7 |
| 2027 tracks — IAM and Vulnerability Management | [03-2027-identity-vm.md](03-2027-identity-vm.md) | 16 |
| 2027 tracks — SOC, Platform, Network Engineering | [04-2027-soc-platform-neteng.md](04-2027-soc-platform-neteng.md) | 26 |
| Cyber-physical CTF pack | [05-cyber-physical-ctf.md](05-cyber-physical-ctf.md) | 3 |
| AI agentic-skill labs | [06-ai-agentic-labs.md](06-ai-agentic-labs.md) | 10 |
| API security labs | [07-api-security-labs.md](07-api-security-labs.md) | 10 |
| DNS and email integrity labs | [08-network-dns-email.md](08-network-dns-email.md) | 3 |
| **Total** | | **82** |

## CTF format

Each lab entry uses the same fields the platform's `lab.yaml` and harness need:

- **Slug, title, track, level, difficulty, minutes, points, prerequisites**
- **Flag** — `OCR{...}` in the lab definition; public copies use `<flag_n>`
- **Scenario and objective** — the learner's brief, synthetic only
- **Environment** — service/host names and ports (never a hardcoded subnet)
- **Tasks** — the observable work the learner must do
- **Hints** — three staged hints; the last points at evidence, not the flag
- **Test steps** — the checks the lab must satisfy; canonical commands and
  expected output live in `platform/tester/manifests/<slug>.yaml`
- **Evidence and assessment** — notebook/artefact fields for the rubric
- **Alignment** — competency IDs, NICE role codes, ATT&CK mappings
- **Workbook and quiz** — page title, questions, and concept checks
- **Instructor key** — the intended path and what a correct answer proves
- **Defensive takeaway** — the control, the detection, and its limits

### Level and difficulty conventions

`Track/Level` records the source curriculum position, not a difficulty score:
pathway and CTF packs (Detection, Space, Cyber-Physical) use their track tier,
while chapter-based packs (AI, API, DNS/email) keep the source chapter number.
Always use `Difficulty` for learner readiness. Two deliberate exceptions to
the usual tier-to-difficulty pairing are recorded here:
`network-0-6-dnssec-chain-of-trust` is level 0 / intermediate because level 0
is the Network foundations chapter and DNSSEC builds on the preceding email/DNS
labs; `cyber-physical-1-1-ghost-horizon` is level 1 / intermediate because it
is the track's first lab but assumes the network prerequisite.

Quiz length follows the same pattern: standard labs use a 3-question concept
check, while `detection-3-2-multi-stage-hunt`, `ntn-4-1-mission-resilience-case`,
`identity-7-1-iam-capstone`, `vm-8-1-vulnerability-management-capstone`,
`soc-8-1-security-onion-capstone`, `platform-9-1-platform-engineering-capstone`,
and `neteng-9-1-network-engineering-capstone` use 5-question concept checks.

## Alignment needed when a lab is brought back

1. Create `platform/labs/<Track>/<slug>/lab.yaml` and the `docker-compose.yml`
   plus any container source or fixture data. Use synthetic prose and data only.
2. Add the chapter and lab to `curriculum-manifest.yaml`, the track's
   `_track_quiz.yaml` (or lab `quiz.yaml`), and any workbook page under
   `Workbook/`.
3. Generate the tester manifest (`scripts/generate-lab-manifests.py`), then
   competency contracts, lab outcomes, badge competencies, and NICE mappings
   with their `--check` commands; never hand-edit generated records.
4. Classify the lab for the evidence notebook: either set
   `analyst_finding_required: true` (the default in this pack) or add a reviewed
   reason to `evidence-notebook-opt-outs.yaml`.
5. Add any new achievement or recognition entry in
   `platform/backend/app/data/achievements.yaml` (see
   [09-success-and-recognition.md](09-success-and-recognition.md)) and keep the
   generated `badge-competencies.yaml` regenerated from the contracts.
6. Refresh counts, documentation, integrity manifest, and the signed supply
   chain lock in the same change.

## Guardrails used in this pack

- No real addresses, hostnames, personal data, credentials, or live targets.
- Every hosted lab is deterministic, offline, and reads only synthetic data.
- Offensive steps are paired with a defensive control and detection question.
- A flag proves solvability; the evidence notebook and rubric carry the grade.
- CTF pack public templates use `<flag_n>`; real `OCR{...}` values stay in lab
  definitions and the private flag store.
