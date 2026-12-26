# Roadmap

The authoritative roadmap is [docs/RELEASE-6-SCOPE.md](../docs/RELEASE-6-SCOPE.md)
and the current backlog is tracked in
[docs/NEXT-STEPS.md](../docs/NEXT-STEPS.md) and
[docs/TRACKED-EXCEPTIONS.md](../docs/TRACKED-EXCEPTIONS.md).

## Release 6 direction (evidence-first teaching)

- **Competency and evidence:** the contracts and evidence engine exist;
  continue keeping contracts current and connect capstones, rubrics, and
  reports without claiming competency from a flag alone.
- **Instructor analytics:** cohort-level dashboards are planned; the internal
  requirement is under 2 seconds at p95 for 200 learners and no aggregate below
  five learners.
- **Deployment:** single-host Compose remains the reference; HA/Kubernetes is
  not started.
- **Federation and AI Mentor:** design only; no learner data in federation
  bundles or AI prompts.

## Content expansion without platform drift

The project intends to keep adding labs while protecting platform stability:

- new labs follow the metadata contract, workbook schema, tested starter
  template, and automated static/live harness gates;
- community contributions go through the contribution workflow in
  [CONTRIBUTING.md](../CONTRIBUTING.md) and the lab creation tooling in
  `scripts/create-lab.py` / `scripts/new-lab.py`;
- platform quality and content development remain separate workstreams so a
  new lab cannot bypass release, isolation, or security checks.

## Near-term quality work

- Finish host systemd unit installation and validation.
- Complete outstanding security hardening items in
  [docs/TRACKED-EXCEPTIONS.md](../docs/TRACKED-EXCEPTIONS.md).
- Commission independent accessibility and security review where resources
  allow.
- Continue reducing static flags and completing NICE mapping review.
- Add learner/instructor evidence from controlled classroom pilots without
  overstating the sample.
