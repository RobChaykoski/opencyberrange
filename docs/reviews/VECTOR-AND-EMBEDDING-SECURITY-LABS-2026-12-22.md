# Vector and embedding security lab recommendations — 22 December 2026

Status: **recommendations recorded, not implemented.** This is a lab/content
roadmap for the OpenCyberRange catalogue, mapped to **OWASP LLM08:2025 "Vector
and Embedding Weaknesses"**. Open-source projects and CVEs mentioned here were
not code-reviewed or licence-audited in this pass; verify versions, licences,
and current advisories before adopting or pinning anything. All lab data must be
synthetic.

## Why this is worth teaching

OWASP describes vector and embedding weaknesses as flaws in how vectors and
embeddings are generated, stored, or retrieved that can be exploited to inject
harmful content, manipulate model outputs, or access sensitive information. The
vector database is also attacked like any data store. Reported examples include
a ChromaDB unauth API exposure leading to server compromise ("ChromaToast",
CVE-2026-45829) and a post-auth IDOR resolving collections by UUID without
tenant/database filtering (CVE-2026-45830). Exposure is common: among 1,170
internet-accessible Chroma databases, roughly one third exposed collections.

## Lab ideas

Design each as a vulnerable build plus a "fixed" build, with synthetic data
only.

| # | Lab | What students do | Defence they learn |
|---|---|---|---|
| 1 | **Exposed vector database** | Discover an unauthenticated vector DB on the lab network, list collections, and read synthetic "HR" documents | Authentication, network isolation, no public ports |
| 2 | **Cross-tenant leak** | Find a retrieval query with no tenant filter, or guess a collection ID, and read another tenant's chunks | Tenant filter or row-level security at query time, unguessable IDs, authorization on every collection |
| 3 | **Knowledge-base poisoning** | Plant one document so a target query returns attacker content. Research reports that injecting fewer than 5 poisoned documents into a database with over 1,000,000 chunks can exceed 90% top-1 retrieval attack success. | Ingestion validation, provenance, quarantine, and review |
| 4 | **Indirect prompt injection through retrieval** | Hide instructions in a document so the assistant leaks data or changes behaviour (a public PoC embeds malicious instructions in ingested documents to manipulate downstream LLM behaviour). | Treat retrieved text as untrusted, output handling, least privilege, no egress |
| 5 | **Embedding inversion** | Given leaked vectors from a small synthetic set, reconstruct sensitive text; research shows inversion models can translate intercepted vectors back into original documents or user queries. | Don't embed secrets, access control on vectors, treat embeddings as sensitive data |
| 6 | **Permission-aware retrieval bypass** | Exploit a "confused deputy": the assistant retrieves with its own broad rights instead of the user's. | Per-user ACL applied at retrieval, not in the prompt |
| 7 | **Hub documents** | A crafted document shows up for almost every query. Blue-team lab: use a detector to find it. (Cisco released an Apache-2.0 adversarial hubness detector with adapters for major vector databases.) | Retrieval anomaly monitoring |
| 8 | **Patch and contain** | A vulnerable pinned version runs in an isolated lab. Students detect exposure, identify the CVE, patch, restrict egress, and rotate credentials the database held. (A compromise yields embeddings and credentials the database process uses for embedding providers, object storage, and orchestration.) | Vulnerability management, secrets hygiene |
| 9 | **Regression-test your RAG** | Build a small attack suite and run it in CI against a RAG pipeline (similar to a project offering a 45-scenario CI suite with regression alerts when a new chunk, model, or prompt change makes the pipeline more vulnerable). | Security testing as a pipeline step |
| 10 | **Capstone: threat-model a RAG assistant** | Map threats to OWASP LLM08, MITRE ATLAS, and NIST AI RMF, then propose controls. | Design review |

Labs 1, 2, and 8 are classic infrastructure and authorization problems that fit
the existing lab format well. Labs 3, 5, 7, and 9 can be built with no language
model at all.

## Open-source examples to evaluate

Verify maturity, licence compatibility, and isolation before adopting; several
are small, young, or one-person projects.

- **OWASP Agentic AI GOAT** — deliberately vulnerable agentic AI store with
  Workshop mode and synthetic data; OWASP Incubator under GPL-3.0; check
  maturity/licence before bundling.
- **OWASP AI Vulnerabilities Playground (AIVP)** — about 55 progressive labs on
  prompt injection, indirect injection, agentic exploitation, and context
  boundary attacks.
- **OWASP FinBot CTF** — interactive CTF on autonomous AI system
  vulnerabilities.
- **DVAP (Damn Vulnerable AI Platform)** — local, no cloud/paid APIs, 15 labs
  including RAG and memory poisoning.
- **RAG Poisoning POC (Prompt Security)** — small PoC using LangChain with
  Chroma or Weaviate; ideas for labs 3 and 4.
- **Hemlock** — RAG security lab with reproducible attack cases and local-model
  support through Ollama; useful for lab 9.
- Other local AI-security labs often listed together: Damn Vulnerable LLM
  Agent, LLMGoat, LLM-OWASP-LAB; PortSwigger Web LLM attacks, Gandalf, and
  Prompt Airlines (free, not open source) as background.
- A free RAG-exploitation/vector-database-attacks course module is useful
  background for authors.

## How to build them on this platform

1. **Make most labs deterministic, with no LLM.** Language models vary each run,
   which makes flag checking and fairness hard. For labs 1-3, 5, and 7, the
   observable "vulnerability" can be retrieved chunks and vector-search results
   alone. Use an LLM only in labs that need one (4, 6, 9), with a small local
   model (Ollama), fixed seed, low temperature, and flags found in the database
   or retrieved text rather than free-form model output.
2. **Pre-bake everything.** Include the vector database, embedding model, and
   sample data in the image. Existing egress isolation keeps the lab offline,
   which matters because some real flaws involve fetching model files from the
   internet.
3. **Use synthetic data only** (fake employees, fake tickets), as the OWASP
   projects do.
4. **Reuse existing lab tooling:** Compose allowlist (vector DB containers fit
   it), flag engine and hints, RangeBox as the attacker desktop, per-student
   isolation, and the exercise structure for hints and defensive takeaways. Add
   a "fixed" version of each lab as a code-review or hardening exercise.
5. **Mind capacity.** Embedding and language models use CPU, memory, and
   possibly GPUs. Test concurrent-student capacity per host; consider a shared
   model server inside the lab network with per-student rate limits.
6. **Map to competencies:** add a small "AI and data-layer security" strand to
   the competency map referencing OWASP LLM08, MITRE ATLAS, and NIST AI RMF so
   instructors can assign it and evidence counts toward it.
7. **Defensive labs matter as much as offensive ones:** include detection,
   monitoring, and fixing.

## Safety notes

- Keep any lab with a real known-vulnerable version inside the isolated network,
  behind the same controls as other vulnerable targets, and label the CVE and
  the fix.
- Do not publish working exploit code outside the lab. Describe the concept and
  defence in public docs.
- Do not point students at real vector databases or real services, including
  production data.

## Where to start

Build **labs 1 and 2 first** (exposed vector database and cross-tenant leak):
they need no language model, run on existing isolation, and teach the two most
common real-world mistakes. Then add **lab 3** (poisoning), and **lab 9** as the
CI-testing capstone. Draft the lab specifications in the existing lab format
(objectives, Compose file, synthetic data, flags, hints, defensive takeaway) for
the first two.

## Sources

Links supplied by the reviewer for lab-authoring research (verify current
wording, versions, and licence terms before adopting):

- [OWASP LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm08)
- [CSA research note — ChromaDB RCE / vector database exposure](https://labs.cloudsecurityalliance.org/research/csa-research-note-chromadb-rce-ai-vector-database-20260520-c/)
- [OWASP Agentic AI GOAT](https://owasp.org/projects/agentic-ai-goat)
- [DVAP — Damn Vulnerable AI Platform](https://github.com/sonuoffsec/DVAP)

## Related

- [Compliance, post-quantum, and vector search recommendations](COMPLIANCE-PQC-AND-SEARCH-RECOMMENDATIONS-2026-12-22.md)
- [All-pages skill review and recommendations](ALL-PAGES-SKILL-REVIEW-2026-12-22.md)
- [Release 6 scope](../RELEASE-6-SCOPE.md)
- [Documentation update backlog](../DOCUMENTATION-UPDATE-BACKLOG.md)
