# PLAT07: Calico Network Policy and eBPF

<!-- BEGIN GENERATED CHAPTER POSITION -->
!!! note "Curriculum position"
    **Chapter:** `PLAT07` — Calico Network Policy and eBPF
    **Prerequisites:** `PLAT02` — Kubernetes Fundamentals and Hardening
    **Recommended next:** `PLAT08` — Istio Service Mesh
<!-- END GENERATED CHAPTER POSITION -->

This chapter contains one synthetic, offline exercise: **Calico Network Policy and eBPF** (`platform-7-1-calico-network-policy`).

A mock Calico policy simulator exposes a pod that can reach the cloud metadata IP.

## Chapter outcomes
- Write Calico network policy, test egress controls, and explain CNI policy differences without running two CNIs at once.
- Analyse the synthetic evidence for Calico Network Policy and eBPF and record what supports each conclusion.
- Document one observation, one interpretation, and a confidence level from the investigation.
- Recommend the defensive control that addresses the weakness and state what it leaves open.

## Safety and scope
All data, hostnames, credentials, and identifiers are synthetic. Use only the simulator host shown in the RangeBox panel and never a real system or service.
