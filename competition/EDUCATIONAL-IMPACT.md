# Educational impact

## Learning design

OpenCyberRange structures learning in three connected layers:

1. **Task completion** — the learner performs the exercise and submits the flag
   or artifact.
2. **Conceptual understanding** — workbook analysis questions and defensive
   takeaways ask the learner to explain what happened and why.
3. **Applied competency** — reviewed competency contracts map each lab to
   competencies and evidence types; capstones and pathway roles reuse them.

The platform records completions, attempts, hints, workbook answers, evidence,
and reviews. For detail, see
[the learning framework](../docs/LEARNING-FRAMEWORK.md),
[the competency framework](../docs/COMPETENCY-FRAMEWORK.md), and
[the evidence-notebook coverage](../docs/EVIDENCE-NOTEBOOK-COVERAGE.md).

## What a learner gains from the demonstration labs

Each selected lab states measurable learning outcomes (for example, *explain
the difference between a domain name and an IP address* or *write Sigma or KQL
detection rules for at least two observed techniques*). The full mapping is in
[LEARNING-OUTCOMES-EVIDENCE-MATRIX.md](LEARNING-OUTCOMES-EVIDENCE-MATRIX.md).

## Evidence available today

- **230 reviewed lab competency contracts** (`platform/backend/app/data/competency-contracts.yaml`).
- **230 NICE mappings** — currently provisional/machine-generated in
  `platform/backend/app/data/nice/lab-mappings.yaml`, with review status
  recorded per lab.
- **Workbook pages for 219 labs**, including scenario, activities, evidence
  requirements, and analysis questions.
- **Static lab-release proof:** `scripts/lab-release-proof.py` reports 230 labs
  with 0 failures; 180 pass all nine criteria and 50 are marked for review on
  `difficulty_evidence`.
- **Tester manifests and path plans** for each lab; `lab_qa.py --static` and
  `validate-lab.py --all` are CI gates.

## Evidence that is not yet available

- No controlled pre/post learning study or independent educational evaluation
  is recorded. Pilot metrics are operational signals, not proof of learning.
- Instructor-facing rubrics and Bloom's taxonomy labels are proposed in this
  package; they are not yet stored as authoritative fields for every lab.
- Human verification of lab solving is limited (the ledger records a small
  number of author-verified runs), so independent live validation of every
  demonstration lab remains recommended before a judged event.

These boundaries are intentional so that progress and assessment claims remain
defensible. See [KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md).
