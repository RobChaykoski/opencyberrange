# AWS security tools companion map

Status: **external reference map** (January 2027). This page records how
OpenCyberRange uses
[`toniblyx/my-arsenal-of-aws-security-tools`](https://github.com/toniblyx/my-arsenal-of-aws-security-tools)
as a reference taxonomy for cloud-security tooling and future simulated-cloud
labs. The upstream list is a single README of links; nothing from it is copied
into this repository.

## Licence and handling

- Upstream licence: **Apache-2.0** (see the upstream `LICENSE` file).
- OpenCyberRange treats the list as **link-only reference material**. Tool
  names and categories are public facts; descriptions and curated annotations
  here are original summaries.
- If any upstream text is ever copied, keep the Apache-2.0 notice and licence
  text with it.

## Tool categories mapped to OpenCyberRange

The upstream list groups tools into defensive assessment, offensive,
purple-teaming, continuous auditing, DFIR, development security, S3 auditing,
training, and other. The table maps those themes to current repositories and
the simulated-cloud roadmap in [`SIMULATED-CLOUD.md`](SIMULATED-CLOUD.md).

| Category | Example tools (link-only) | OpenCyberRange use today | Next step |
|---|---|---|---|
| Cloud posture / defensive assessment | Prowler, ScoutSuite, Steampipe/Powerpipe | `docs/ECOSYSTEM-TOOLING-MAP.md` lists Prowler as primary and Steampipe as inventory; Platform Engineering and Identity labs cover cloud control concepts | Simulated-cloud lab against LocalStack account; no real cloud account required |
| IAM least-privilege analysis | Cloudsplaining, Policy Sentry | `identity-5-2-access-review-jml`, `identity-2-2-managed-identity-to-runcommand`, `identity-3-2-entra-hybrid-identity` cover IAM review concepts | Add IAM policy diff/least-privilege exercise using LocalStack |
| S3 and storage auditing | CloudSploit-style scanners, bucket analyzers | `web-12-7-ssrf-outbound-fetch-design` and simulated-cloud design include object-store exposure scenarios | LocalStack S3 bucket policy lab |
| Offensive cloud tooling | CloudGoat, Pacu, enumerate-iam | No bundled offensive cloud labs; teachers can use the simulated-cloud design as the sandbox boundary | Optional isolated LocalStack-only offensive lab module |
| Continuous auditing / detection | AWS Config-style checks, CloudTrail analytics | Detection/Identity labs include audit-log concepts; `platform/simulated-cloud` scaffold documents CloudTrail-shaped events | CloudTrail-style event triage lab |
| DFIR and incident response | CloudTrail/CloudWatch log analyzers, S3 access-log tools | `docs/DFIR-PATHWAY.md` and `docs/DETECTION-ENGINEERING-PATHWAY.md` provide the general workflow | Synthetic CloudTrail triage bundle |
| Development security / IaC | Checkov, tfsec, Terrascan, Semgrep, CodeQL | `platform-4-1-terraform-iac-security`, `web-11-6-devsecops-pipeline`, `software-security-3-4-negative-tests-and-evidence` | Map IaC scanning tools to the static-analysis companion |
| Training and labs | CloudGoat, flaws.cloud, AWSGoat (external hosted labs) | Not bundled; learners may use external authorised labs with no platform credentials | Keep hosted labs reference-only |

## Rules for cloud-security material

1. **No real cloud credentials or accounts.** Every exercise must target
   LocalStack, Azurite, or another local mock control plane; never point a
   learner at a live AWS/Azure/GCP tenant.
2. **No live offensive tools in the platform stack.** CloudGoat, Pacu, and
   enumeration tools stay optional learner installs or isolated lab targets.
3. **Pin and review tool installs.** Any future lab image that adds a tool must
   record the version, licence, SBOM entry, and image pin.
4. **Keep the platform boundary.** Cloud lab targets never receive platform
   tokens, tenant data, or outbound egress to a real cloud API.

## Relationship to the existing ecosystem map

`docs/ECOSYSTEM-TOOLING-MAP.md` already names Prowler, Cloudsplaining,
Steampipe/Powerpipe, TruffleHog, and Cloud Custodian as project-role tools. This
companion page adds the AWS-arsenal categories that are not yet exercised and
keeps the reference link-only. The simulated-cloud scaffold remains the source
of truth for the local control-plane design.
