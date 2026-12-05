# Learner launch flow

What actually happens between "I clicked the lab" and "my flag was accepted".
Useful when a launch fails: the diagram names the stage, so a support ticket can
say *where* it stopped instead of "it does not work".

```mermaid
flowchart TD
    A[Learner signs in] --> B{Course or catalogue}
    B -->|Course lab| C[Lab page: objective, workbook, hints]
    B -->|Catalogue| C
    C --> D[Launch]
    D --> E[Session created<br/>containers + per-session bridge]
    E --> F{Build or reuse images}
    F -->|Cached| G[Targets start]
    F -->|First run| H[Image build]
    H --> G
    G --> I[Access path ready<br/>RangeBox :6080 or VPN]
    I --> J[Learner works the exercise]
    J --> K[Submit flag]
    K --> L{Accepted?}
    L -->|No| J
    L -->|Yes| M[Completion recorded]
    M --> N[Evidence and reflection]
    N --> O[Rubric review]
    O --> P[Competency and certificate]

    E -.failure.-> R[Learner recovery model]
    G -.failure.-> R
    I -.failure.-> R
    R --> D
```

## Stages

| Stage | What happens | Typical failure | Where to look |
|---|---|---|---|
| Sign-in | Session token, role, course scope | Wrong role: lab not visible | Role and course enrolment |
| Lab page | Objective, workbook link, hints | Workbook 404: chapter not mapped | Workbook panel, chapter mapping |
| Launch | Session row, per-session bridge, containers | Quota or capacity error | Admin → sessions, host disk |
| Images | Cached images used; first run builds | Build failure or disk full | Deploy log, `docker images` |
| Access | RangeBox on 6080 or WireGuard peer | Port not reachable, VPN not connected | Session panel, VPN status |
| Exercise | Targets reachable, hints available | One target down | Exercise diagnostics |
| Flag | Compared server-side, rotation per session | Rejected: wrong string or stale flag | Objective text, flag source |
| Evidence | Submission stored, rubric applies | Missing artifact | Evidence view |
| Review | Instructor accepts, returns, or requests more | Backlog grows | Coaching queue |
| Completion | Competency evidence, certificate eligibility | Unmeasured state | Learner profile |

## Failure branches

Every stage on the left can fail; the recovery model owns the learner-facing
answer. The short version:

- **Refresh** reconnects to the same session.
- **Reload desktop** rebuilds the RangeBox view.
- **Reconnect** re-establishes the transport.
- **Relaunch** starts a new session; submitted flags are kept.
- **Stop** ends the session; only an operator or instructor should do this.

See [Learner recovery model](LEARNER-RECOVERY-MODEL.md) for the table and the
three-line message to give a class.

## What the learner never sees

- Container names, bridge subnets, or host paths.
- Whether an image was cached or built.
- Other learners' sessions or targets.

The flow stops at the lab page and the desktop; everything below is the
platform's job.
