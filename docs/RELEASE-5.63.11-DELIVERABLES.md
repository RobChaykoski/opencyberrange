# Release 5.63.11 deliverables

Date: 2026-11-30

A correctness patch for the practice-evidence surfaces. The DNA score, the
profile career card, the Career Atlas, and the evidence portfolio now derive
from the work a learner actually completed.

## Cyber DNA and affinities

- Investigator and DFIR affinity require OSINT, forensics, malware, or
  network-analysis work. General reconnaissance and the network track no longer
  count.
- Affinity counters always include explicit zeroes, so old-only practice is not
  reported as recent.
- Formula `2026.15`. Existing snapshots keep their recorded formula version.

## Career alignment and Atlas

- The profile **Career alignment** card is built from completed lab tracks, then
  specific categories. It states the count used and shows **No aligned path
  yet** when nothing maps. Builder no longer implies AppSec.
- Career Atlas families require completed labs in their own tracks or
  categories. Generic dimension scores cannot unlock a family. Atlas `2026.2`.
- The AppSec family uses the `web` certification path instead of an unmapped
  `software-security` key.

## Evidence portfolio

- Grading a lab submission creates an evidence record. A score at or above 70 is
  accepted immediately; below 70 is collected for review.
- Accepted workbook and submission evidence is counted per competency axis in
  the radar and portfolio. Flag and quiz evidence is not double counted.
- An adapter failure is logged and cannot undo the grade.

## Interface

- Capstone Builder uses the platform surface tokens and one divided plan body
  instead of white fallback panels and stacked boxes.
- The privacy notice and youth summary have a fixed **Close** control that
  closes the tab or returns to the previous page.

## Verification

- Backend suite 820 passed; frontend 119 passed and the production build
  succeeds.
- Database-backed suites for submissions, radar, Skill DNA, Career Atlas,
  journey tickets, and tool sync pass on the test database.
- Documentation, links, data dictionary, publication audit, and manual build
  pass.
