# NTS01 Chapter Review: Orbital Relay Incident Brief

**Time:** 30–40 minutes | **Independent submission**

## Situation
A housekeeping analyst reports a reaction-wheel anomaly. A separate assessment finds the simulated command gateway may accept unauthenticated mode changes. Engineering proposes signing commands but has not yet demonstrated replay resistance. Operations needs a recommendation that preserves safe spacecraft behavior.

## Tasks
1. **Evidence (25 points):** Cite two telemetry measurements, timestamps and data-quality caveats. Do not claim a physical fault is proven by low variance alone.
2. **Command finding (20 points):** Identify policy, request, response and independent state evidence. Explicitly say when state cannot be verified.
3. **Threat model (20 points):** Explain attacker capability, trust boundary, authorization and replay risk; separate observed behavior from hypothetical threats.
4. **Remediation (20 points):** Recommend authentication/integrity, role authorization, replay protection and operational interlocks. Name a failure mode for each.
5. **Communication (15 points):** Write a 150–250 word manager brief with severity rationale, immediate action, validation and uncertainty.

## Submission format
- One-page technical triage record with timestamped evidence and command trace.
- One control-verification matrix (executed or clearly marked planned).
- Manager brief with the headings: Observed; Risk; Immediate containment; Long-term fix; Verification; Uncertainty.

## Self-check
- [ ] I separated telemetry observation from mechanical diagnosis.
- [ ] I did not equate HTTP success with a verified state transition.
- [ ] I distinguished authentication, authorization and replay resistance.
- [ ] I described a safe failure path and a positive regression test.
- [ ] I clearly labelled simulator limitations and untested claims.
