# Documentation index

Start with the source of truth, then choose the section that matches your role.
The signed tag and [`versions.yaml`](../versions.yaml) win over any page.

## Start here

| Document | Use it for |
|---|---|
| [Project overview pack](_project_overview/README.md) | Infrastructure, internal network map, software versions, data dictionary, and OpenAPI export |
| [Production deployment statement](PRODUCTION-DEPLOYMENT-STATEMENT.md) | The deployed release, cutover state, and evidence |
| [Deployment runbook](DEPLOYMENT-RUNBOOK.md) | Operating the development and production hosts |
| [Validation report](VALIDATION-REPORT.md) | Historical 5.17.7 validation snapshot; current evidence is CI and the deployment statement |
| [Lab and content counts](COUNTS.md) | The canonical 319-lab definitions and counts |
| [Cryptography bill of materials](CBOM.md) | Algorithms, protocols, key material, libraries, and post-quantum posture |
| [Deployment topology and sizing](DEPLOYMENT-TOPOLOGY-AND-SIZING.md) | Supported shape, ports, and database budget |
| [Release 6.0 rehearsal plan](RELEASE-6.0-REHEARSAL.md) | Entry gates, clean-install, migration, restore drill, and close-out for Release 6.0 |

## Browse by intent

| I want to… | Start with |
|---|---|
| Teach a course | [Pilot 2 instructor pack](PILOT-2-INSTRUCTOR-PACK.md), [Instructor workflow guide](INSTRUCTOR-WORKFLOW-GUIDE.md), [A learner's day](LEARNER-JOURNEY.md) |
| Check sector coverage | [Catalogue coverage](CATALOGUE-COVERAGE.md) and [counts](COUNTS.md) |
| Install the platform | [Server deployment](../Manual-Lite/00_Server_Deployment/), [prerequisites](../Manual-Lite/00_Server_Deployment/01_Prerequisites.md), [local deployment](../Manual-Lite/00_Server_Deployment/02_Local_Deployment.md) |
| Operate or upgrade a host | [Deployment runbook](DEPLOYMENT-RUNBOOK.md), [upgrade guide](../Manual-Lite/00_Server_Deployment/07_Upgrade_And_Verify.md), [backup and restore](BACKUP-RESTORE-TEST.md) |
| Understand the design | [Architecture](ARCHITECTURE.md), [architecture hub](architecture/index.md) |
| Review security and privacy | [Security policy](../SECURITY.md), [privacy notice](PRIVACY-NOTICE.md), [security hub](security/index.md), [tracked exceptions](TRACKED-EXCEPTIONS.md), [flag exposure](FLAG-EXPOSURE.md) |
| Build or review curriculum | [Learning framework](LEARNING-FRAMEWORK.md), [curriculum map](../Workbook/CURRICULUM.md), [NICE mapping](NICE-MAPPING.md), [OSINT resources](OSINT-RESOURCES.md), [learning resources](LEARNING-RESOURCES.md) |
| Look up a fact or limit | [Counts](COUNTS.md), [supported versions](SUPPORTED-VERSIONS.md), [API error codes](API-ERROR-CODES.md), [data dictionary](DATA-DICTIONARY.md) |
| Trace history or a past release | [Release tags](RELEASES.md), [changelog](../CHANGELOG.md), [archive](archive/README.md) |

## Browse by area

- [Architecture](architecture/index.md)
- [Operations](operations/index.md)
- [Curriculum and assessment](curriculum/index.md)
- [Security](security/index.md)
- [Integrations](integrations/index.md)
- [Compliance and procurement](compliance/index.md)
- [Archive](archive/README.md)

## Documentation governance

The set is grouped by the decision a reader is making. Every document has one
group, a label set, a review cadence, and a storage/retention class.

- [Documentation hub](documentation/README.md) — how the set is governed
- [Documentation standard](documentation/DOCUMENTATION-STANDARDS.md) — groups,
  labels, scoring, cadence, NIST mapping, storage, and retention
- [Document review form](documentation/DOCUMENT-REVIEW-FORM.md) — acknowledge a
  requirement, assign a relevance and quality score, set the review timeline
- Groups: [governance](documentation/groups/governance.md),
  [architecture](documentation/groups/architecture.md),
  [operations](documentation/groups/operations.md),
  [security](documentation/groups/security.md),
  [curriculum](documentation/groups/curriculum.md),
  [integrations](documentation/groups/integrations.md),
  [product](documentation/groups/product.md),
  [research](documentation/groups/research.md),
  [archive](documentation/groups/archive.md), and
  [documentation](documentation/groups/documentation.md)

## Release and governance

- [Competition evaluation package](../competition/README.md)
- [Release tags](RELEASES.md)
- [Changelog](../CHANGELOG.md)
- [Contributors and branches](CONTRIBUTORS-AND-BRANCHES.md)
- [Editions](EDITIONS.md) and [supported versions](SUPPORTED-VERSIONS.md)
- [Upgrade waves](UPGRADE-WAVES.md)
- [Security policy](../SECURITY.md), [privacy summary](../PRIVACY.md), and
  [code of conduct](../CODE_OF_CONDUCT.md)
- [Contributing](../CONTRIBUTING.md), [support](../SUPPORT.md), and
  [licensing](../LICENSING.md)
- [Repository hygiene](REPOSITORY-HYGIENE.md) and
  [MkDocs governance](MKDOCS-GOVERNANCE.md)
- [Tracked exceptions and open findings](TRACKED-EXCEPTIONS.md)
- [Governance](../GOVERNANCE.md) and [citation](../CITATION.cff)
- [Beginning Cybersecurity pathway rename](BEGINNING-PATHWAY-RENAME.md)
- [Future labs: DMARC, DKIM, and DNSSEC](FUTURE-LABS-DNS-EMAIL.md)
- [Age inclusivity](AGE-INCLUSIVITY.md) and [privacy exclusion audit](PRIVACY-AUDIT.md)
- [Wiki CSP hardening design](WIKI-CSP-HARDENING.md)
- [TLS renewal runbook](TLS-RENEWAL.md)
- [Monitoring and the dead-man switch](MONITORING.md)
- [Curriculum review backlog](CURRICULUM-REVIEW-BACKLOG.md)
- [Curriculum revision plan](CURRICULUM-REVISION-PLAN.md)
- [Connected journeys](CONNECTED-JOURNEYS.md)
- [Release 6.5 evidence retention](RELEASE-6.5-EVIDENCE-RETENTION.md)
- [Course data contract and consent](COURSE-DATA-CONTRACT.md)
- [Lab revision acceptance tests](LAB-REVISION-ACCEPTANCE-TESTS.md)
- [Instructor implementation kit](INSTRUCTOR-IMPLEMENTATION-KIT.md)
- [Learner course guide](LEARNER-COURSE-GUIDE.md)
- [Lab submission object](LAB-SUBMISSION-OBJECT.md)
- [Platform-enforced lab topology](PLATFORM-TOPOLOGY-ENFORCEMENT.md)
- [Open-source readiness](OPEN-SOURCE-READINESS.md)
- [Legal and institutional readiness](LEGAL-READINESS.md)
- [Flag exposure](FLAG-EXPOSURE.md)
- [Upstream licence permission request](UPSTREAM-LICENSE-PERMISSION-REQUEST.md)
- [External resource evaluation - January 2027](INTEGRATION-EVALUATION-2027-01.md)
- [BunkerWeb edge WAF (optional)](BUNKERWEB-WAF.md)
- [OWASP ASVS 4.0 lab map](OWASP-ASVS-4.0-LAB-MAP.md)
- [AD-Attack-Defense companion map](AD-ATTACK-DEFENSE-COMPANION.md)
- [AWS security tools companion map](AWS-SECURITY-TOOLS-COMPANION.md)
- [Awesome-list submission kit](AWESOME-LIST-SUBMISSIONS.md)

## Release 6 planning

Release 6.0 is in progress. The competency review tooling and the evidence
ledger are implemented; capstones, analytics, scale, federation, and the AI
mentor remain. The order is competency, evidence, capstones and analytics,
scale, federation, then the AI mentor.

- [Release 6 scope](RELEASE-6-SCOPE.md)
- [Next steps](NEXT-STEPS.md) — the open work and the blockers
- [Release deliverables archive](archive/release-deliverables/README.md) — per-release notes for 5.39.0 through 5.65.56
- [Journey tickets: support as the first ticket type](JOURNEY-TICKETS.md)
- [Pilot 2 readiness](PILOT-2-READINESS.md), [operations](PILOT-2-OPERATIONS.md), and [checklist](PILOT-2-CHECKLIST.md)
- [Lab tool coverage and audit](LAB-TOOL-AUDIT.md)
- [Refreshing the manual screenshots](MANUAL-SCREENSHOTS.md)
- [All-pages skill review and recommendations](reviews/ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
- [Backend security and performance review](reviews/BACKEND-SECURITY-PERFORMANCE-REVIEW-2026-12-22.md)
- [Release safety and operations recommendations](reviews/RELEASE-SAFETY-RECOMMENDATIONS-2026-12-22.md)
- [Repository polish and cleanup recommendations](reviews/REPO-POLISH-AND-CLEANUP-2026-12-22.md)
- [CI enforcement, secrets hygiene, and privacy operations recommendations](reviews/CI-SECRETS-AND-PRIVACY-RECOMMENDATIONS-2026-12-22.md)
- [Compliance, post-quantum, and vector search recommendations](reviews/COMPLIANCE-PQC-AND-SEARCH-RECOMMENDATIONS-2026-12-22.md)
- [Vector and embedding security lab recommendations](reviews/VECTOR-AND-EMBEDDING-SECURITY-LABS-2026-12-22.md)
- [Student Lab Workspace MVP](STUDENT-LAB-WORKSPACE-MVP.md)
- [Documentation update backlog](DOCUMENTATION-UPDATE-BACKLOG.md)
- [Code review, 30 November 2026](CODE-REVIEW-2026-11-30.md)
- [Services audit, 30 November 2026](SERVICES-AUDIT-2026-11-30.md)
- [Release tags and release records](RELEASES.md) — every earlier release, in order
- [Program layer: organizations, scenarios, transcript, and analytics](PROGRAM-LAYER.md)
- [The Age of Foundations](FOUNDATIONS.md)
- [The Living Archive](LIVING-ARCHIVE.md)
- [Security review log, 24 November 2026](SECURITY-REVIEW-2026-11-24.md)
- [Code and database review, 24 November 2026](CODE-AND-DATABASE-REVIEW-2026-11-24.md)
- [Alembic baseline and drift](ALEMBIC-BASELINE.md)
- [Alembic drift inventory](ALEMBIC-DRIFT-INVENTORY.md)
- [Docker host isolation ADR](decisions/0007-docker-host-isolation.md)
- [Threat awareness ADR](decisions/0008-threat-awareness.md)
- [Threat-awareness operations](THREAT-AWARENESS-OPERATIONS.md)
- [Intelligence sources ADR](decisions/0009-intelligence-sources.md)
- [Consent RLS ADR](decisions/0010-consent-rls.md)
- [Dependency and image workflow](DEPENDENCY-WORKFLOW.md)
- [Competency contract review guide](COMPETENCY-REVIEW-GUIDE.md)
- [Competency review cycle](COMPETENCY-REVIEW-CYCLE.md)
- [Competency review campaign](reviews/COMPETENCY-REVIEW-CAMPAIGN.md)
- [Learner-visible scores](LEARNER-VISIBLE-SCORES.md)
- [Certification practice](PRACTICE-EXAMS.md)
- [Identity and Quests](IDENTITY-QUESTS.md)
- [Impact and Legacy](IMPACT-AND-LEGACY.md)
- [Achievements and recognition](ACHIEVEMENTS.md)
- [Digital Cyber Transcript](DIGITAL-CYBER-TRANSCRIPT.md)
- [Competency Framework](COMPETENCY-FRAMEWORK.md)
- [Evidence Engine](EVIDENCE-ENGINE.md)
- [Capstone Builder](CAPSTONE-BUILDER.md)
- [Instructor Analytics](INSTRUCTOR-ANALYTICS.md)
- [HA and Kubernetes](HA-AND-KUBERNETES.md)
- [Federation](FEDERATION.md)
- [AI Mentor](AI-MENTOR.md)
- [Language and localization](LANGUAGE-AND-LOCALIZATION.md)
- [API error codes](API-ERROR-CODES.md)
- [ADR 0005: Release 6 is evidence-first](decisions/0005-release-6-evidence-first.md)
- [ADR 0006: Identity platform roles](decisions/0006-identity-platform-roles.md)

## Architecture and security

- [Architecture](ARCHITECTURE.md)
- [Authorization service](AUTHORIZATION-SERVICE.md) and [RBAC/PBAC](RBAC-PBAC.md)
- [Tenant isolation status](TENANT-ISOLATION-STATUS.md)
- [Security events](SECURITY-EVENTS.md) and [auth lifecycle](AUTH-LIFECYCLE.md)
- [Database integrity](DATABASE-INTEGRITY.md) and [migrations](DATABASE-MIGRATIONS.md)
- [Supply chain](SUPPLY-CHAIN.md)
- [Backup and restore testing](BACKUP-RESTORE-TEST.md) and
  [backup security](BACKUP-SECURITY.md)
- [Operations monitoring](OPERATIONS-MONITORING.md) and
  [host-script security](HOST-SCRIPT-SECURITY.md)
- [Independent security testing](INDEPENDENT-SECURITY-TESTING.md)

## Curriculum and assessment

- [Learning framework](LEARNING-FRAMEWORK.md)
- [Lab metadata schema](LAB-METADATA-SCHEMA.md) and [lab outcomes](LAB-OUTCOMES.md)
- [Lab freshness](LAB-FRESHNESS.md)
- [Lab Definitions Repository](LAB-DEFINITIONS-REPOSITORY.md) and
  [exercise export/import](EXERCISE-EXPORT-IMPORT.md)
- [Competency contracts](COMPETENCY-CONTRACTS.md), [review queue](COMPETENCY-REVIEW-QUEUE.md), and [review packets](reviews/competency/README.md)
- [Active Directory pathway](ACTIVE-DIRECTORY-PATHWAY.md)
- [Modern application-security pathway](MODERN-APP-SECURITY-PATHWAY.md)
- [DFIR pathway](DFIR-PATHWAY.md) and [detection engineering](DETECTION-ENGINEERING-PATHWAY.md)
- [AI governance and security pathway](AI-GOVERNANCE-AND-SECURITY-PATHWAY.md)
- [Supply chain security pathway](SUPPLY-CHAIN-SECURITY-PATHWAY.md)
- [Cyber Leadership Academy pilot design](LEADERSHIP-ACADEMY.md)
- [Content gap analysis](CONTENT-GAP-ANALYSIS.md)
- [Employer capability gaps](EMPLOYER-CAPABILITY-GAPS.md)
- [Curriculum drift report](CURRICULUM-DRIFT-REPORT.md)
- [Educational provenance and external-source licence boundaries](EDUCATIONAL-PROVENANCE.md)

## Workforce readiness and learning analytics

- [Cyber Workforce Readiness Framework](CYBER-WORKFORCE-READINESS-FRAMEWORK.md)
- [Employer capability gaps](EMPLOYER-CAPABILITY-GAPS.md)
- [Role readiness scoring](ROLE-READINESS-SCORING.md) and
  [job matching](WORKFORCE-READINESS-JOB-MATCHING.md)
- [Digital Cyber Transcript](DIGITAL-CYBER-TRANSCRIPT.md)
- [Competency matrix and lab health](COMPETENCY-MATRIX-AND-LAB-HEALTH.md)
- [Learner Development Vector](LEARNER-DEVELOPMENT-VECTOR.md)
- [Learning signal indices](LEARNING-SIGNAL-INDICES.md)
- [Learner archetypes](LEARNER-ARCHETYPES.md)
- [Cyber Workforce Risk Score](CYBER-WORKFORCE-RISK-SCORE.md) and
  [student risk engine](STUDENT-RISK-ENGINE.md)
- [Multi-student incident scenarios](MULTI-STUDENT-SCENARIOS.md)
- [Attack simulation dashboard](ATTACK-SIMULATION-DASHBOARD.md)
- [Information design: progressive disclosure](INFORMATION-DESIGN-PROGRESSIVE-DISCLOSURE.md)


## Privacy and data protection

- [Privacy notice](PRIVACY-NOTICE.md)
- [Privacy and data deletion](PRIVACY-AND-DATA-DELETION.md)
- [Data classification](DATA-CLASSIFICATION.md) and [data labels](DATA-LABELS.md)
- [Consent revocation](CONSENT-REVOCATION.md) and [retention policies](RETENTION-POLICIES.md)
- [Survey privacy](SURVEY-PRIVACY.md)
- [Data processing agreement template](DPA-TEMPLATE.md)

## Operations and procurement

- [OS support](OS-SUPPORT.md) and [browser matrix](BROWSER-MATRIX.md)
- [MinIO object storage design note](MINIO-OBJECT-STORAGE.md)
- [Simulated cloud range](SIMULATED-CLOUD.md)
- [Deployment status](archive/status-dashboard-5.30.md) (archived 5.30 snapshot)
- [Host health dashboard plan](HEALTH-DASHBOARD-PLAN.md) and [monitoring instance](../deploy/monitoring/README.md)
- [Community events calendar](COMMUNITY-EVENTS-CALENDAR.md)
- [2027 curriculum tracks](CURRICULUM-TRACKS-2027.md)
- [NICE Framework ingestion](NICE-FRAMEWORK-INGESTION.md)
- [SFIA 9 ingestion plan](SFIA-9-INGESTION.md)
- [Tenant isolation status](TENANT-ISOLATION-STATUS.md) and [two-tenant pilot](TWO-TENANT-PILOT.md)
- [Role capability and reporting model](ROLE-CAPABILITY-MODEL.md)
- [Reporting roadmap](REPORTING-ROADMAP.md)
- [OpenGRC training-to-control contract](OPENGRC-TRAINING-CONTROL-CONTRACT.md)
- [Procurement requirements](PROCUREMENT-REQUIREMENTS.md) and [compliance](COMPLIANCE.md)
- [HECVAT](HECVAT.md)
- [Manual screenshots](MANUAL-SCREENSHOTS.md)

## Historical records

These are retained for provenance. They are not current operating guidance.

- [Release 4 close-out](archive/RELEASE-4-CLOSE-OUT.md)
- [Repository cutover](archive/CUTOVER-TO-CANONICAL-REPO.md)
- [Upgrade to latest GA plan](archive/UPGRADE-TO-LATEST-GA-PLAN.md)
- [2.7.0 plan](archive/2.7.0-PLAN.md)
- The `docs/reviews/` directory (dated review and demo-data records)

For a full list, browse the directory or the MkDocs navigation in
[`mkdocs-manual-lite.yml`](../mkdocs-manual-lite.yml).
