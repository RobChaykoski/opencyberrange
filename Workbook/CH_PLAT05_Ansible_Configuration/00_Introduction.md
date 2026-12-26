# PLAT05: Ansible and Configuration Management

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `PLAT05` — Ansible and Configuration Management
    **Prerequisites:** `PLAT01` — Docker and Container Security
    **Recommended next:** `PLAT06` — Cilium eBPF Networking, Security, and Hubble
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Ansible and Configuration Management** (`platform-5-1-ansible-configuration-management`).

A playbook fixture sets `no_log: false` around a password task, uses `shell` with untrusted input, and leaves SSH password auth enabled.

## Chapter outcomes
- Apply secure configuration management: least privilege, no logged secrets, validated changes, and vault/secret handling.
- Analyse the synthetic evidence for Ansible and Configuration Management and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
