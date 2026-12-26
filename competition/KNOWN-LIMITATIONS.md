# Known limitations and unverified claims

This page is deliberately conservative. If a claim is not listed as verified
below, treat it as unverified.

## Verified at the release baseline

- Signed release `v5.65.90`, signed supply-chain lock, and stable runtime
  integrity manifest.
- CI/quality/security gates green on the release commit; frontend and backend
  test suites passed locally; tenant-isolation probe passed.
- Development backup and restore drill passed with matching counts for tracked
  tables; production deployment completed with rollback images.
- 230 lab definitions, 219 workbook-mapped labs, 230 reviewed competency
  contracts; static lab QA and lab-release-proof gates pass (50 labs remain in
  `review` for `difficulty_evidence`).

## Known gaps and partial items

From [docs/TRACKED-EXCEPTIONS.md](../docs/TRACKED-EXCEPTIONS.md) and the
release scope:

- **Host systemd units:** updated boot-unit files are in the checkout, but
  installing them on both hosts requires interactive `sudo`; `ocr-db-integrity`
  host state is not yet green on both hosts.
- **Security review:** parts of `docker_manager.py` remain unreviewed (HS-06),
  the Kasm/noVNC trust-boundary documentation and test are open (HS-07), the
  wiki CSP still uses `unsafe-inline` for scripts pending browser verification
  (RB-06 partial), under-18 exclusion for `course_pulse_comments` and
  `survey_responses` is open (RB-05), and off-host backup encryption / restore
  stays operator-controlled (RB-08 partial).
- **Rollback:** automated point-in-time restore is partial; the runbook and
  restore drill are documented and tested.
- **Static flags:** 74 labs still use a static flag; 156 rotate per session.
- **NICE mapping:** machine-generated provisional mappings; subject-matter
  review remains for some mappings.
- **Human verification:** only a small number of labs have recorded independent
  human verification runs; the full three-run live harness has not been
  completed for every lab.
- **Accessibility:** no external audit, VPAT, or WCAG certification; manual
  browser/zoom/screen-reader matrix still needed.
- **Security testing:** no independent third-party penetration test or
  compliance certification.
- **Educational impact:** no controlled pre/post study; operational metrics are
  not proof of learning gains.
- **Architecture scope:** single-host Compose is the supported reference;
  multi-tenancy, HA/Kubernetes, federation, and AI Mentor are deferred or
  design-only. Localization is groundwork only.
- **Suites on CI:** 4 bash-script restore-drill tests are skipped on Windows
  local runs and run in the Linux CI/host environment instead.

## Claims that should not be made

- "WCAG certified" or "VPAT complete."
- "Penetration-tested" or "vulnerability-free."
- "Proven to improve learning outcomes."
- "Fixes every lab" or "all labs independently live-verified."
- Any hardware capacity claim beyond the documented load-test baseline.
