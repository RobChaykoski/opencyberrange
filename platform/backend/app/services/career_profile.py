"""Career-profile dossiers for development and demonstration profiles.

The dossier is an export surface, not a new scoring model. It combines the
learner's Cyber DNA, learning evidence, course participation, and general
external resources into a readable snapshot. It must stay descriptive and
positive: no ranking, no prediction of employability, and no claim that a
learner is ready for a particular job.

This module is used by the development seed/export scripts. It deliberately
reads existing records and does not write learner data.
"""

from __future__ import annotations

import html
from datetime import datetime, timezone

from sqlalchemy.orm import Session, joinedload

from app.models import Achievement, CourseEnrollment, Lab, LabCompletion, Level, User
from app.services.achievements import ACHIEVEMENT_LABELS
from app.services.career_explorer import build_career_atlas
from app.services.feature_flags import advanced_dna_insights_enabled
from app.services.learning_opportunities import credentials_for_user
from app.services.skill_dna import build_skill_dna
from app.services.skill_momentum import build_momentum


EXTERNAL_RESOURCES = (
    {
        "label": "Security Certification Roadmap (Paul Jerimy)",
        "url": "https://pauljerimy.com/security-certification-roadmap/",
        "use": "Compare certification families and role paths. Verify every requirement with the vendor.",
    },
    {
        "label": "CISO MindMap 2026 (Rafeeq Rehman)",
        "url": "https://rafeeqrehman.com/wp-content/uploads/2026/04/CISO-MindMap-2026.pdf",
        "use": "See how technical work connects to governance, risk, architecture, and leadership.",
    },
    {
        "label": "SWOCTS Resources",
        "url": "https://swocts.com/resources",
        "use": "Find free training, community, and academic entry points that complement the range.",
    },
    {
        "label": "MalOps Peaky Blinders challenge",
        "url": "https://malops.io/challenges/peakyblinders",
        "use": "An external malware-analysis practice reference. It is linked for exploration only; its content is not copied or reproduced here.",
    },
    {
        "label": "Hack The Box Academy",
        "url": "https://academy.hackthebox.com/",
        "use": "External hands-on practice and structured learning paths. Linked as a reference; content is not copied.",
    },
    {
        "label": "PacketLabs",
        "url": "https://www.packetlabs.net/",
        "use": "External penetration-testing and security-research reference. Linked for exploration only.",
    },
    {
        "label": "Cisco Networking Academy",
        "url": "https://www.netacad.com/",
        "use": "External networking and cybersecurity courses. Linked for exploration only.",
    },
    {
        "label": "LabShock",
        "url": "https://labshock.io/",
        "use": "External IoT and OT/ICS cybersecurity training reference. Linked for exploration only; content is not copied.",
    },
    {
        "label": "Centri: Mental Health in Cybersecurity",
        "url": "https://www.centri.org/courses/mental-health-in-cybersecurity",
        "use": "Free short course on imposter syndrome, burnout, stress, and alert fatigue. Reference only; verify provider terms.",
    },
    {
        "label": "Centri free cybersecurity courses",
        "url": "https://www.centri.org/training?prices=Free",
        "use": "Free introductory defensive-security courses. Reference only; verify current course and certificate terms.",
    },
    {
        "label": "PortSwigger Web Security Academy labs",
        "url": "https://portswigger.net/web-security/all-labs",
        "use": "Free web-security practice labs on provider-hosted targets. Use authorised targets only.",
    },
    {
        "label": "CyberStart Canada",
        "url": "https://cybersecurecatalyst.ca/cyberstart/",
        "use": "Gamified introductory cybersecurity program for youth and students. Verify current eligibility with the provider.",
    },
    {
        "label": "Great Learning Academy free cybersecurity courses",
        "url": "https://www.mygreatlearning.com/cybersecurity/free-courses",
        "use": "Free introductory courses with provider-issued certificates of completion. Verify current provider terms.",
    },
    {
        "label": "Dark Reading Resource Library",
        "url": "https://www.darkreading.com/resources",
        "use": "Industry reports, webinars, and vendor-sponsored resources for current-awareness reading.",
    },
)


def _clean_solves(completions: list[LabCompletion]) -> int:
    return sum(
        1 for row in completions
        if (row.hints_used or 0) == 0 and (row.attempts or 1) <= 1
    )


def _rate(part: int, total: int) -> float:
    return round(part / total * 100, 1) if total else 0.0


def _achievement_labels(db: Session, user_id: int) -> list[str]:
    rows = (
        db.query(Achievement)
        .filter(Achievement.user_id == user_id)
        .order_by(Achievement.awarded_at.asc())
        .all()
    )
    labels = []
    for row in rows:
        label = ACHIEVEMENT_LABELS.get(
            row.achievement_type,
            row.achievement_type.replace("_", " ").title(),
        )
        if label not in labels:
            labels.append(label)
    return labels


def _courses(db: Session, user_id: int) -> list[dict]:
    rows = (
        db.query(CourseEnrollment)
        .options(joinedload(CourseEnrollment.course))
        .filter(CourseEnrollment.user_id == user_id)
        .all()
    )
    return [
        {
            "code": row.course.code,
            "name": row.course.name,
            "semester": row.course.semester,
        }
        for row in rows
        if row.course is not None
    ]


def _completed_labs(db: Session, user_id: int) -> list[dict]:
    rows = (
        db.query(LabCompletion)
        .options(
            joinedload(LabCompletion.lab)
            .joinedload(Lab.level)
            .joinedload(Level.track)
        )
        .filter(LabCompletion.user_id == user_id)
        .order_by(LabCompletion.completed_at.asc())
        .all()
    )
    result = []
    for row in rows:
        lab = row.lab
        track = lab.level.track if lab and lab.level and lab.level.track else None
        result.append({
            "name": lab.name if lab else "Unknown exercise",
            "category": (lab.category if lab else None) or "general",
            "difficulty": (lab.difficulty if lab else None) or "unknown",
            "track": track.name if track else "Uncategorised",
            "minutes": row.time_spent_minutes or 0,
            "hints": row.hints_used or 0,
            "attempts": row.attempts or 1,
            "completed_at": row.completed_at.isoformat() if row.completed_at else None,
        })
    return result


def build_career_dossier(db: Session, user: User) -> dict:
    """Build a positive, evidence-based career snapshot for one learner."""
    dna = build_skill_dna(db, user)
    advanced = advanced_dna_insights_enabled(db)
    external_credentials = credentials_for_user(db, user.id)
    if advanced:
        momentum = build_momentum(db, user)
        next_labs = {
            row["key"]: row["next_lab"]
            for row in momentum["branches"]
            if row.get("next_lab")
        }
        atlas = build_career_atlas(
            dna,
            next_labs=next_labs,
            external_credentials=external_credentials,
        )
    else:
        momentum = None
        atlas = None
    completed = _completed_labs(db, user.id)
    completions = (
        db.query(LabCompletion)
        .filter(LabCompletion.user_id == user.id)
        .all()
    )
    total_minutes = sum(row.time_spent_minutes or 0 for row in completions)
    clean = _clean_solves(completions)
    advanced = sum(
        1 for row in completed
        if str(row["difficulty"]).lower() in {"advanced", "expert"}
    )
    recommended = [
        row for row in dna["affinities"]
        if row["recommended"] and row.get("evidence_count", 0) > 0
    ]

    next_steps = []
    for affinity in recommended[:2]:
        next_steps.append({
            "title": affinity["label"],
            "action": affinity["next_step"],
            "why": affinity["evidence"],
        })
    if not next_steps:
        next_steps.append({
            "title": "Start with one exercise",
            "action": "Open a beginner exercise and complete it without worrying about the score.",
            "why": "A single completion gives the Cyber DNA model its first evidence.",
        })

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "identity": {
            "username": user.username,
            "display_name": user.display_name,
            "email": user.email,
            "organization": user.organization,
            "member_since": user.created_at.isoformat() if user.created_at else None,
        },
        "headline": (
            "A positive, evidence-based snapshot of what this learner has "
            "practised. It is a conversation starter, not a job label."
        ),
        "cyber_dna": {
            "formula_version": dna["formula_version"],
            "factor_weights": dna.get("factor_weights"),
            "overall": dna["overall"],
            "tier": dna["tier"],
            "class": dna["class"],
            "dimensions": dna["dimensions"],
            "affinities": dna["affinities"],
            "equipped_title": dna["titles"]["equipped"]["label"],
        },
        "momentum": momentum,
        "career_atlas": atlas,
        "external_credentials": external_credentials,
        "learning": {
            "completed_exercises": len(completions),
            "started_exercises": dna["signals"]["started_labs"],
            "learning_minutes": total_minutes,
            "learning_hours": round(total_minutes / 60, 1),
            "clean_solves": clean,
            "hint_free_rate": _rate(
                sum(1 for row in completions if (row.hints_used or 0) == 0),
                len(completions),
            ),
            "first_attempt_rate": _rate(
                sum(1 for row in completions if (row.attempts or 1) <= 1),
                len(completions),
            ),
            "advanced_exercises": advanced,
        },
        "courses": _courses(db, user.id),
        "achievements": _achievement_labels(db, user.id),
        "recommended_next_steps": next_steps,
        "external_resources": list(EXTERNAL_RESOURCES),
        "reflection_questions": [
            "Which activity felt most energising: finding a way in, defending a system, investigating evidence, or leading a group?",
            "Which recommended next step can you try in the next two weeks?",
            "What evidence would you want to show an instructor, mentor, or employer after that step?",
        ],
        "privacy_note": (
            "This dossier contains the learner's own activity. Do not use it for "
            "admissions, hiring, ranking, or high-stakes decisions. Career "
            "affinities are practice signals, not predictions."
        ),
    }


def _money(value: int, currency: str) -> str:
    if currency == "CAD":
        return f"CAD ${value:,}"
    if currency == "USD":
        return f"USD ${value:,}"
    return f"{value:,} {currency}"


def _momentum_markdown(dossier: dict) -> list[str]:
    momentum = dossier.get("momentum")
    if not momentum:
        return []
    lines = [
        "",
        "## Momentum and friction",
        "",
        momentum["window"],
        "",
        f"**Next move:** {momentum['next_move']}",
        "",
        "| Branch | Status | Completed | Hint use | First attempt | Friction | Movement |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for row in momentum["branches"]:
        lines.append(
            f"| {row['label']} | {row['status_label']} | {row['completed']} | "
            f"{row['hint_rate']:g}% | {row['first_attempt_rate']:g}% | "
            f"{row['friction_score']} | {row['movement']['label']} |"
        )
    if momentum["stuck_points"]:
        lines.extend(["", "### Where the friction is", ""])
        for point in momentum["stuck_points"]:
            lines.append(
                f"- **{point['lab']}** ({point['branch']}): "
                f"{point['reason']} — {point['evidence']}"
            )
    if momentum["gaining"]:
        lines.extend(["", "### Where practice is gaining", ""])
        for row in momentum["gaining"]:
            lines.append(f"- **{row['branch']}:** {row['evidence']}")
    lines.extend(["", momentum["disclaimer"]])
    return lines


def _career_atlas_markdown(dossier: dict) -> list[str]:
    atlas = dossier.get("career_atlas")
    if not atlas:
        return []
    lines = [
        "",
        "## Career atlas",
        "",
        atlas["disclaimer"],
        "",
        f"**Salary note:** {atlas['salary_note']}",
        "",
        "| Family | Branch | Unlock | Match | Next step |",
        "|---|---|---|---:|---|",
    ]
    for family in atlas["families"]:
        lines.append(
            f"| {family['label']} | {family['branch_label']} | "
            f"{family['unlock_state'].replace('_', ' ')} | "
            f"{family['match_score']} | {family['next_step']} |"
        )
    lines.extend(["", "### Roles and salary bands", ""])
    for family in atlas["families"]:
        lines.append(f"#### {family['label']}")
        lines.append("")
        lines.append(family["summary"])
        lines.append("")
        lines.append("| Role | Level | Canada (annual) | United States (annual) |")
        lines.append("|---|---|---|---|")
        for role in family["roles"]:
            ca = role["salary"]["ca"]
            us = role["salary"]["us"]
            lines.append(
                f"| {role['title']} | {role['level']} | "
                f"{_money(ca['low'], ca['currency'])} – "
                f"{_money(ca['high'], ca['currency'])} "
                f"(median {_money(ca['median'], ca['currency'])}) | "
                f"{_money(us['low'], us['currency'])} – "
                f"{_money(us['high'], us['currency'])} "
                f"(median {_money(us['median'], us['currency'])}) |"
            )
        lines.append("")
    lines.extend(["", "### Salary sources", ""])
    for source in atlas["sources"]:
        lines.append(
            f"- [{source['label']}]({source['url']}) — {source['detail']} "
            f"{source['basis']}"
        )
    return lines


def _external_credentials_markdown(dossier: dict) -> list[str]:
    rows = dossier.get("external_credentials") or []
    lines = ["", "## External credentials", ""]
    if not rows:
        lines.append("No self-reported external credentials recorded.")
        return lines
    lines.append(
        "Self-reported supporting signals, not verified platform evidence."
    )
    lines.append("")
    lines.append("| Credential | Issuer | Type | Earned | Subject | Career families |")
    lines.append("|---|---|---|---|---|---|")
    for row in rows:
        families = ", ".join(row.get("career_family_keys") or []) or "Unmapped"
        lines.append(
            f"| {row.get('title', '')} | {row.get('issuer', '')} | "
            f"{row.get('credential_type', '')} | {row.get('earned_at') or 'Not set'} | "
            f"{row.get('subject_label') or row.get('subject') or 'Not set'} | {families} |"
        )
    return lines


def render_markdown(dossier: dict) -> str:
    dna = dossier["cyber_dna"]
    learning = dossier["learning"]
    lines = [
        f"# Career profile: {dossier['identity']['display_name']}",
        "",
        dossier["headline"],
        "",
        "## At a glance",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Username | {dossier['identity']['username']} |",
        f"| Organisation | {dossier['identity']['organization'] or 'Not set'} |",
        f"| Cyber DNA class | {dna['class']['class_name']} ({dna['class']['label']}) |",
        f"| Overall tier | {dna['tier']} |",
        f"| Completed exercises | {learning['completed_exercises']} |",
        f"| Learning time | {learning['learning_hours']} hours |",
        f"| Clean solves | {learning['clean_solves']} |",
        "",
        "## Cyber DNA traits",
        "",
        "| Trait | Class | Tier | Score | Evidence |",
        "|---|---|---|---:|---|",
    ]
    for row in dna["dimensions"]:
        lines.append(
            f"| {row['label']} | {row['class_name']} | {row['tier']} | "
            f"{row['score']} | {row['evidence']} |"
        )
    lines.extend([
        "",
        "## Practice affinities",
        "",
        "| Affinity | Evidence | Recommended |",
        "|---|---|---|",
    ])
    for row in dna["affinities"]:
        lines.append(
            f"| {row['label']} | {row['evidence']} ({row['evidence_level'].replace('_', ' ')}) | "
            f"{'Yes' if row['recommended'] else 'No'} |"
        )
    lines.extend(_momentum_markdown(dossier))
    lines.extend(_career_atlas_markdown(dossier))
    lines.extend(_external_credentials_markdown(dossier))
    lines.extend([
        "",
        "## Recommended next steps",
        "",
    ])
    for step in dossier["recommended_next_steps"]:
        lines.append(f"- **{step['title']}:** {step['action']}  ")
        lines.append(f"  Why: {step['why']}")
    lines.extend([
        "",
        "## Courses",
        "",
    ])
    if dossier["courses"]:
        for course in dossier["courses"]:
            lines.append(f"- {course['code']} · {course['name']} ({course['semester']})")
    else:
        lines.append("- No course enrolment yet.")
    lines.extend([
        "",
        "## Achievements",
        "",
    ])
    if dossier["achievements"]:
        for label in dossier["achievements"]:
            lines.append(f"- {label}")
    else:
        lines.append("- No achievements yet.")
    lines.extend([
        "",
        "## Reflection questions",
        "",
    ])
    for question in dossier["reflection_questions"]:
        lines.append(f"- {question}")
    lines.extend([
        "",
        "## External resources",
        "",
        "These links are references, not copies of their content.",
        "",
    ])
    for resource in dossier["external_resources"]:
        lines.append(f"- [{resource['label']}]({resource['url']}) — {resource['use']}")
    lines.extend([
        "",
        "## Privacy",
        "",
        dossier["privacy_note"],
        "",
    ])
    return "\n".join(lines)


def _momentum_html(dossier: dict, esc) -> str:
    momentum = dossier.get("momentum")
    if not momentum:
        return ""
    rows = "".join(
        f"<tr><th scope=\"row\">{esc(row['label'])}</th>"
        f"<td>{esc(row['status_label'])}</td>"
        f"<td class=\"num\">{row['completed']}</td>"
        f"<td class=\"num\">{row['hint_rate']:g}%</td>"
        f"<td class=\"num\">{row['first_attempt_rate']:g}%</td>"
        f"<td class=\"num\">{row['friction_score']}</td>"
        f"<td>{esc(row['movement']['label'])}</td></tr>"
        for row in momentum["branches"]
    )
    stuck = "".join(
        f"<li><strong>{esc(point['lab'])}</strong> ({esc(point['branch'])}): "
        f"{esc(point['reason'])} — {esc(point['evidence'])}</li>"
        for point in momentum["stuck_points"]
    )
    gaining = "".join(
        f"<li><strong>{esc(row['branch'])}:</strong> {esc(row['evidence'])}</li>"
        for row in momentum["gaining"]
    )
    return f"""
  <h2>Momentum and friction</h2>
  <div class="panel">
    <p>{esc(momentum['window'])}</p>
    <p><strong>Next move:</strong> {esc(momentum['next_move'])}</p>
    <table>
      <thead><tr><th scope="col">Branch</th><th scope="col">Status</th><th scope="col">Completed</th><th scope="col">Hint use</th><th scope="col">First attempt</th><th scope="col">Friction</th><th scope="col">Movement</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
  {f'<h3>Where the friction is</h3><ul>{stuck}</ul>' if stuck else ''}
  {f'<h3>Where practice is gaining</h3><ul>{gaining}</ul>' if gaining else ''}
  <p class="muted">{esc(momentum['disclaimer'])}</p>
"""


def _career_atlas_html(dossier: dict, esc) -> str:
    atlas = dossier.get("career_atlas")
    if not atlas:
        return ""
    cards = []
    for family in atlas["families"]:
        role_rows = "".join(
            f"<tr><th scope=\"row\">{esc(role['title'])}</th>"
            f"<td>{esc(role['level'])}</td>"
            f"<td class=\"num\">{esc(_money(role['salary']['ca']['low'], role['salary']['ca']['currency']))} – "
            f"{esc(_money(role['salary']['ca']['high'], role['salary']['ca']['currency']))}<br>"
            f"<span class=\"muted\">median {esc(_money(role['salary']['ca']['median'], role['salary']['ca']['currency']))}</span></td>"
            f"<td class=\"num\">{esc(_money(role['salary']['us']['low'], role['salary']['us']['currency']))} – "
            f"{esc(_money(role['salary']['us']['high'], role['salary']['us']['currency']))}<br>"
            f"<span class=\"muted\">median {esc(_money(role['salary']['us']['median'], role['salary']['us']['currency']))}</span></td></tr>"
            for role in family["roles"]
        )
        cards.append(
            f"<article class=\"affinity{' recommended' if family.get('recommended') else ''}\">"
            f"<div class=\"affinity-head\"><strong>{esc(family['label'])}</strong>"
            f"<span>{esc(family['unlock_state'].replace('_', ' '))}</span></div>"
            f"<p>{esc(family['summary'])}</p>"
            f"<p class=\"evidence\">Branch: {esc(family['branch_label'])} · "
            f"Match {family['match_score']}/100 · {esc(family['unlock_hint'])}</p>"
            f"<p><strong>Next:</strong> {esc(family['next_step'])}</p>"
            f"<table><thead><tr><th scope=\"col\">Role</th><th scope=\"col\">Level</th>"
            f"<th scope=\"col\">Canada</th><th scope=\"col\">United States</th></tr></thead>"
            f"<tbody>{role_rows}</tbody></table></article>"
        )
    sources = "".join(
        f"<li><a href=\"{esc(source['url'])}\" rel=\"noopener noreferrer\">{esc(source['label'])}</a>"
        f"<br><span class=\"muted\">{esc(source['detail'])} {esc(source['basis'])}</span></li>"
        for source in atlas["sources"]
    )
    return f"""
  <h2>Career atlas</h2>
  <p class="muted">{esc(atlas['disclaimer'])}</p>
  <p class="muted">{esc(atlas['salary_note'])}</p>
  <div class="affinities">{''.join(cards)}</div>
  <h3>Salary sources</h3>
  <ul>{sources}</ul>
"""


def _external_credentials_html(dossier: dict, esc) -> str:
    rows = dossier.get("external_credentials") or []
    if not rows:
        return "<h2>External credentials</h2><p class=\"muted\">No self-reported external credentials recorded.</p>"
    items = "".join(
        f"<li><strong>{esc(row.get('title'))}</strong> — {esc(row.get('issuer'))} "
        f"<span class=\"muted\">({esc(row.get('credential_type'))}; "
        f"{esc(row.get('subject_label') or row.get('subject') or 'unmapped')}; "
        f"self-reported)</span></li>"
        for row in rows
    )
    return (
        "<h2>External credentials</h2>"
        "<p class=\"muted\">Self-reported supporting signals, not verified platform evidence.</p>"
        f"<ul>{items}</ul>"
    )


def render_html(dossier: dict) -> str:
    def esc(value) -> str:
        return html.escape(str(value or ""))

    dna = dossier["cyber_dna"]
    learning = dossier["learning"]
    trait_rows = "".join(
        f"<tr><th scope=\"row\">{esc(row['label'])}</th>"
        f"<td>{esc(row['class_name'])}</td><td>{esc(row['tier'])}</td>"
        f"<td class=\"num\">{row['score']}</td><td>{esc(row['evidence'])}</td></tr>"
        for row in dna["dimensions"]
    )
    affinity_rows = "".join(
        f"<article class=\"affinity{' recommended' if row['recommended'] else ''}\">"
        f"<div class=\"affinity-head\"><strong>{esc(row['label'])}</strong>"
        f"<span>{esc(row['evidence_level'].replace('_', ' '))}</span></div>"
        f"<p>{esc(row['summary'])}</p><p class=\"evidence\">{esc(row['evidence'])}</p>"
        f"<p><strong>Next:</strong> {esc(row['next_step'])}</p>"
        f"<p class=\"roles\"><strong>Roles:</strong> {esc(', '.join(row['roles']))}</p>"
        f"</article>"
        for row in dna["affinities"]
    )
    next_steps = "".join(
        f"<li><strong>{esc(step['title'])}:</strong> {esc(step['action'])}"
        f"<br><span class=\"muted\">Why: {esc(step['why'])}</span></li>"
        for step in dossier["recommended_next_steps"]
    )
    courses = "".join(
        f"<li>{esc(course['code'])} · {esc(course['name'])} ({esc(course['semester'])})</li>"
        for course in dossier["courses"]
    ) or "<li>No course enrolment yet.</li>"
    achievements = "".join(
        f"<li>{esc(label)}</li>" for label in dossier["achievements"]
    ) or "<li>No achievements yet.</li>"
    questions = "".join(
        f"<li>{esc(question)}</li>" for question in dossier["reflection_questions"]
    )
    resources = "".join(
        f"<li><a href=\"{esc(resource['url'])}\" rel=\"noopener noreferrer\">"
        f"{esc(resource['label'])}</a><br><span class=\"muted\">{esc(resource['use'])}</span></li>"
        for resource in dossier["external_resources"]
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Career profile: {esc(dossier['identity']['display_name'])}</title>
<style>
  :root {{ color-scheme: dark; --bg:#0f172a; --panel:#1e293b; --line:#334155;
    --text:#f8fafc; --muted:#94a3b8; --accent:#3b82f6; --success:#22c55e; --warning:#f59e0b; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:2rem; background:var(--bg); color:var(--text);
    font:15px/1.55 Inter,system-ui,-apple-system,"Segoe UI",sans-serif; }}
  main {{ max-width: 1080px; margin: 0 auto; }}
  h1,h2 {{ line-height:1.2; }}
  h1 {{ margin:0 0 .35rem; font-size:2rem; }}
  h2 {{ margin:1.8rem 0 .65rem; font-size:1.1rem; }}
  .eyebrow {{ margin:0 0 .35rem; color:var(--accent); font-size:.7rem; font-weight:700;
    letter-spacing:.12em; text-transform:uppercase; }}
  .muted {{ color:var(--muted); }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    gap:.65rem; margin:1.25rem 0; }}
  .stat, .panel, .affinity {{ border:1px solid var(--line); background:var(--panel); border-radius:10px; }}
  .stat {{ padding:.8rem; }}
  .stat strong {{ display:block; font-size:1.35rem; }}
  .stat span {{ color:var(--muted); font-size:.75rem; }}
  .panel {{ padding:1rem; }}
  table {{ width:100%; border-collapse:collapse; font-size:.85rem; }}
  th,td {{ padding:.45rem .5rem; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; }}
  thead th {{ color:var(--muted); font-size:.7rem; text-transform:uppercase; letter-spacing:.05em; }}
  .num {{ font-variant-numeric:tabular-nums; text-align:right; }}
  .affinities {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:.65rem; }}
  .affinity {{ padding:.85rem; }}
  .affinity.recommended {{ border-color:var(--accent); box-shadow:inset 0 0 0 1px var(--accent); }}
  .affinity-head {{ display:flex; justify-content:space-between; gap:.5rem; align-items:flex-start; }}
  .affinity-head span {{ flex:0 0 auto; padding:.15rem .4rem; border-radius:999px;
    background:rgba(59,130,246,.15); color:var(--accent); font-size:.62rem;
    font-weight:700; text-transform:uppercase; letter-spacing:.04em; }}
  .affinity p {{ margin:.35rem 0; font-size:.8rem; color:var(--muted); }}
  .affinity .evidence {{ color:var(--text); }}
  ul {{ margin:.4rem 0; padding-left:1.25rem; }}
  li {{ margin:.35rem 0; }}
  a {{ color:var(--accent); }}
  footer {{ margin-top:2rem; padding-top:1rem; border-top:1px solid var(--line); color:var(--muted); font-size:.75rem; }}
  @media print {{ :root {{ color-scheme: light; --bg:#fff; --panel:#fff; --line:#d8dee9;
    --text:#111827; --muted:#4b5563; --accent:#1d4ed8; }}
    body {{ padding:0; }} .affinity, .stat, .panel {{ break-inside:avoid; }} }}
</style>
</head>
<body>
<main>
  <p class="eyebrow">SWOCTS Cyber Range · Career profile</p>
  <h1>{esc(dossier['identity']['display_name'])}</h1>
  <p class="muted">@{esc(dossier['identity']['username'])} · {esc(dossier['identity']['organization'] or 'Organisation not set')} · generated {esc(dossier['generated_at'][:10])}</p>
  <p>{esc(dossier['headline'])}</p>

  <div class="stats">
    <div class="stat"><strong>{esc(dna['class']['class_name'])}</strong><span>Cyber DNA class</span></div>
    <div class="stat"><strong>{dna['overall']}</strong><span>Overall score · {esc(dna['tier'])}</span></div>
    <div class="stat"><strong>{learning['completed_exercises']}</strong><span>Completed exercises</span></div>
    <div class="stat"><strong>{learning['learning_hours']} h</strong><span>Learning time</span></div>
    <div class="stat"><strong>{learning['clean_solves']}</strong><span>Clean solves</span></div>
  </div>

  <h2>Cyber DNA traits</h2>
  <div class="panel"><table>
    <thead><tr><th scope="col">Trait</th><th scope="col">Class</th><th scope="col">Tier</th><th scope="col">Score</th><th scope="col">Evidence</th></tr></thead>
    <tbody>{trait_rows}</tbody>
  </table></div>

  <h2>Practice affinities</h2>
  <div class="affinities">{affinity_rows}</div>

  {_momentum_html(dossier, esc)}
  {_career_atlas_html(dossier, esc)}
  {_external_credentials_html(dossier, esc)}

  <h2>Recommended next steps</h2>
  <ul>{next_steps}</ul>

  <h2>Courses</h2>
  <ul>{courses}</ul>

  <h2>Achievements</h2>
  <ul>{achievements}</ul>

  <h2>Reflection questions</h2>
  <ul>{questions}</ul>

  <h2>External resources</h2>
  <p class="muted">These links are references, not copies of their content. Verify requirements and availability with the source.</p>
  <ul>{resources}</ul>

  <footer>{esc(dossier['privacy_note'])}</footer>
</main>
</body>
</html>
"""
