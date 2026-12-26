# Orchestration matrix

Use this matrix to choose read-only specialists for each area. Extend existing
OpenCyberRange skills instead of duplicating them.

| Priority | Area / requested skill | Use this skill | Primary evidence |
|---|---|---|---|
| P0 | Cohort coordination | `cohort-test-orchestrator` | readiness report, deduplicated findings |
| P0 | Student journey from registration to lab completion | `opencyberrange-student-tester` | browser walkthrough, timing sheet, screenshots, axe |
| P0 | UX usability, confusing navigation, clicks, feedback | `opencyberrange-design-tester` | task-step notes, screenshots, affordance audit |
| P0 | WCAG 2.2 AA, keyboard, contrast, screen readers, responsive | `opencyberrange-design-tester` | axe-core, keyboard pass, mobile viewport |
| P1 | First-login orientation and onboarding | `opencyberrange-student-tester` | fresh-context walkthrough, Discover/tour evidence |
| P0 | Lab provisioning, start, stop, reset, expiry, cleanup | `lab-lifecycle-validator` | runtime API/logs, Docker state, timing |
| P0 | RangeBox browser-first access | `rangebox-experience-tester` | browser screen, VNC health, container/network state |
| P0 | Lab content quality | `opencyberrange-student-tester` | verbatim workbook walkthrough, manifest checks |
| P1 | Assessment integrity and outcome evidence | `opencyberrange-learning-impact` | completion/evidence persistence, rubric alignment |
| P0 | Instructor workflows | `instructor-workflow-auditor` | instructor UI/API scenarios, persisted records |
| P0 | Admin console controls and resource visibility | `admin-console-auditor` | admin UI/API checks, settings restoration |
| P1 | Role and tenant permissions | `opencyberrange-software-security` | allowed/denied tests, isolation tests |
| P1 | Cohort readiness and scheduling | `cohort-test-orchestrator` plus `instructor-workflow-auditor` | readiness report, cohort rehearsal |
| P0 | Playwright critical workflows | `end-to-end-test-engineer` | repeatable tests, artifacts, console/error checks |
| P0 | Deployment configuration, migrations, secrets, rollback | `deployment-readiness-auditor` | preflight, manifests, signed lock, deploy logs |
| P0 | Reliability, recovery, interrupted sessions | `opencyberrange-ha-architecture` | restart/failover/restore drills, health checks |
| P0 | Security hardening | `opencyberrange-software-security` | security delta review, tests, scans |
| P1 | Performance and capacity | `opencyberrange-ha-architecture` | k6/load results, provisioning latency, host metrics |
| P1 | Technical debt and fragile components | `end-to-end-test-engineer` + `documentation` | tests, inventory, minimal-fix notes |
| P0 | Learning-outcome validation | `opencyberrange-learning-impact` | objective -> activity -> evidence -> assessment map |
| P1 | NICE/Bloom alignment | `opencyberrange-learning-impact` | competency/NICE mapping and level checks |
| P1 | Beginner accessibility review | `opencyberrange-inclusive-curriculum` | plain-language and prior-knowledge review |
| P0 | Cohort test coordination | `cohort-test-orchestrator` | evidence-backed go/no-go |
| P0 | Cohort feedback analysis | `cohort-feedback-analyzer` | coded feedback themes, linked defects |
| P1 | Documentation completeness | `documentation` | student/instructor/admin/operator/troubleshooting matrix |
