# PLAT09: Platform Engineering Capstone

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `PLAT09` — Platform Engineering Capstone
    **Prerequisites:** `PLAT03` — CI/CD with GitHub Actions, GitLab, SonarQube, and Dependency-Check, `PLAT04` — Terraform and Infrastructure as Code, `PLAT05` — Ansible and Configuration Management, `PLAT06` — Cilium eBPF Networking, Security, and Hubble, `PLAT07` — Calico Network Policy and eBPF, `PLAT08` — Istio Service Mesh
    **Recommended next:** `SOC01` — Telemetry Foundations
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Platform Engineering Capstone — Secure Delivery Pipeline** (`platform-9-1-platform-engineering-capstone`).

Build and defend a mock delivery path: container image build → signed supply chain → Kubernetes deployment with restricted policy → Terraform-provisioned namespace → Ansible baseline → mesh policy.

## Chapter outcomes
- Evaluate an end-to-end platform change for security and operability, and produce evidence-backed findings and remediation.
- Analyse the synthetic evidence for Platform Engineering Capstone and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
