# PLAT03: CI/CD with GitHub Actions, GitLab, SonarQube, and Dependency-Check

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `PLAT03` — CI/CD with GitHub Actions, GitLab, SonarQube, and Dependency-Check
    **Prerequisites:** `PLAT01` — Docker and Container Security
    **Recommended next:** `PLAT04` — Terraform and Infrastructure as Code
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **CI/CD with GitHub Actions, GitLab, SonarQube, and Dependency-Check** (`platform-3-1-cicd-pipeline-security`).

A local workflow fixture uses an unpinned third-party action in a pull_request_target workflow and echoes a secret.

## Chapter outcomes
- Apply least-privilege CI permissions, pin actions by SHA, separate untrusted PR code, and scan dependencies.
- Analyse the synthetic evidence for CI/CD with GitHub Actions, GitLab, SonarQube, and Dependency-Check and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
