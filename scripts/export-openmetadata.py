#!/usr/bin/env python3
"""Export OpenCyberRange governance and learning metadata for OpenMetadata.

The export is a deterministic, publication-safe bundle in
``docs/_project_overview/openmetadata/``. It is designed for OpenMetadata
ingestion, reporting, compliance mapping, and the policy context service.

What is exported:
  * lab assets: curriculum, assessment, evidence, NICE, tester, and flag
    posture metadata (never flag values or answer keys);
  * curriculum: tracks, chapters, workbooks, frameworks, competencies,
    achievements, and badge mappings;
  * assessments: contracts, rubrics, and question-bank summaries (no answers);
  * controls: OpenGRC training-to-control mapping;
  * data dictionary: platform tables/fields with authority, retention,
    access, exports, and deletion rules;
  * policy context: ResourceMetadata rows for the context service;
  * relations: lineage-style edges for OpenMetadata lineage and reporting.

Usage:
    python scripts/export-openmetadata.py
    python scripts/export-openmetadata.py --check
    python scripts/export-openmetadata.py --out /tmp/openmetadata
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "_project_overview" / "openmetadata"
BACKEND = ROOT / "platform" / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.services.flag_rotation import inspect as inspect_flag_rotation  # noqa: E402

SCHEMA_VERSION = "1.0"
BUNDLE_NAME = "SWOCTS Cyber Range OpenMetadata export"
GLOSSARY_NAME = "OpenCyberRangeGlossary"
DATA_DIR = ROOT / "platform" / "backend" / "app" / "data"
LABS_DIR = ROOT / "platform" / "labs"
MANIFEST_DIR = ROOT / "platform" / "tester" / "manifests"
WORKBOOK_DIR = ROOT / "Workbook"

# Canonical reporting track slug -> curriculum manifest track id.
TRACK_MANIFEST_ID = {
    "ai": "ai",
    "beginning-cybersecurity": "beginning-cybersecurity",
    "cyber-physical": "cyber-physical",
    "detection": "detection",
    "forensics": "forensics",
    "identity": "identity",
    "linux": "linpt",
    "malware": "malware",
    "metasploit": "msfpt",
    "network": "netfor",
    "network-engineering": "neteng",
    "osint": "osint",
    "ot": "ot",
    "platform-engineering": "platform",
    "security-operations": "soc",
    "software-security": "software-security",
    "space": "ntn",
    "vulnerability-management": "vm",
    "web": "webpt",
    "windows": "winpt",
}
LEGACY_TRACK_SLUG = {manifest_id: slug for slug, manifest_id in TRACK_MANIFEST_ID.items()}

SOURCE_FILES = [
    "versions.yaml",
    "curriculum-manifest.yaml",
    "curriculum-frameworks.yaml",
    "platform/backend/app/data/competency-contracts.yaml",
    "platform/backend/app/data/competency-taxonomy.yaml",
    "platform/backend/app/data/lab-outcomes.yaml",
    "platform/backend/app/data/evidence-notebook-opt-outs.yaml",
    "platform/backend/app/data/nice/lab-mappings.yaml",
    "platform/backend/app/data/nice/nice-v2.2.0.json.gz",
    "platform/backend/app/data/achievements.yaml",
    "platform/backend/app/data/badge-competencies.yaml",
    "platform/backend/app/data/certification-question-banks.yaml",
    "platform/backend/app/data/opengrc-control-map.yaml",
    "docs/DATA-DICTIONARY.md",
    "docs/flag-rotation-baseline.txt",
    "services/context-service/fixtures/metadata.json",
]


def load_yaml(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    return yaml.safe_load(text) or {}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


BINARY_SUFFIXES = {".gz", ".png", ".jpg", ".jpeg", ".webp", ".zip", ".pdf", ".bin"}


def sha256_file(path: Path) -> str:
    """Hash source files identically on Windows and Linux checkouts."""
    data = path.read_bytes()
    if path.suffix.lower() not in BINARY_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def canonical_json(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False, sort_keys=False) + "\n"


FLAG_PATTERN = re.compile(r"OCR\{[^}\n]*\}")


def redact_flag_patterns(value: Any) -> Any:
    """Never let an OCR{...} literal or placeholder leave the lab tree."""
    if isinstance(value, str):
        return FLAG_PATTERN.sub("[answer-key-pattern]", value)
    if isinstance(value, list):
        return [redact_flag_patterns(item) for item in value]
    if isinstance(value, tuple):
        return [redact_flag_patterns(item) for item in value]
    if isinstance(value, dict):
        return {key: redact_flag_patterns(item) for key, item in value.items()}
    return value


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = " ".join(str(value).split()).strip()
    return text or None


def text_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, str):
        return [value]
    return [str(item) for item in value if item is not None]


def count_or_value(value: Any) -> int:
    if isinstance(value, (list, dict, tuple)):
        return len(value)
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def chapter_lookup(manifest: dict) -> dict[str, str]:
    lookup: dict[str, str] = {}
    for track in manifest.get("tracks", []) or []:
        for chapter in track.get("chapters", []) or []:
            directory = str(chapter.get("directory") or "")
            chapter_id = str(chapter.get("id") or "")
            if directory and chapter_id:
                lookup[directory] = chapter_id
    return lookup


def chapter_for_workbook(workbook: str, chapters: dict[str, str]) -> str | None:
    if not workbook:
        return None
    for part in Path(workbook.replace("\\", "/")).parts:
        if part in chapters:
            return chapters[part]
    return None


def workbook_slug(workbook: str) -> str | None:
    parts = [part for part in workbook.replace("\\", "/").split("/") if part]
    if len(parts) >= 3 and parts[0] == "wiki" and parts[1] == "range":
        return parts[2]
    return None


def normalise_slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def resolve_framework(
    lab_slug: str,
    chapter_id: str | None,
    lab: dict,
    frameworks_map: dict,
) -> dict:
    chapter = (frameworks_map.get("chapter_defaults") or {}).get(str(chapter_id or ""), {}) or {}
    override = (frameworks_map.get("lab_overrides") or {}).get(lab_slug, {}) or {}
    primary = (
        lab.get("primary_competency")
        or override.get("primary_competency")
        or chapter.get("primary_competency")
    )
    refs = (
        lab.get("framework_refs")
        or override.get("framework_refs")
        or chapter.get("framework_refs")
        or []
    )
    if isinstance(refs, str):
        refs = [refs]
    refs = list(dict.fromkeys(str(item) for item in refs if item))[:2]
    outcome = clean_text(lab.get("measurable_outcome"))
    if not outcome:
        for item in lab.get("learning_outcomes") or []:
            outcome = clean_text(item)
            if outcome:
                break
    if not outcome:
        outcome = (
            f"Complete {lab.get('title') or lab_slug} and record one observation, "
            "one interpretation, and a confidence level."
        )
    return {
        "primaryCompetency": primary,
        "frameworkRefs": refs,
        "measurableOutcome": outcome,
    }


def parse_markdown_tables(path: Path) -> list[dict]:
    """Parse the reviewed data dictionary into section/table/row records."""
    text = path.read_text(encoding="utf-8")
    section = ""
    tables: list[dict] = []
    current: dict | None = None
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if line.startswith("## "):
            section = line[3:].strip()
            current = None
        elif line.startswith("|"):
            block = []
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                block.append(lines[index].strip())
                index += 1
            rows = [
                [cell.strip() for cell in row.strip("|").split("|")]
                for row in block
                if not re.fullmatch(r"\|?[\s:|-]+\|?", row)
            ]
            if len(rows) >= 2:
                headers = [
                    normalise_slug(cell).replace("-", "_") or "column"
                    for cell in rows[0]
                ]
                data_rows = []
                for row in rows[1:]:
                    if len(row) < len(headers):
                        row = row + [""] * (len(headers) - len(row))
                    data_rows.append(dict(zip(headers, row[: len(headers)])))
                current = {
                    "section": section,
                    "headers": headers,
                    "rows": data_rows,
                }
                tables.append(current)
            continue
        index += 1
    return tables


def derive_field_policy(field: str, row: dict, section: str) -> dict:
    lowered = f"{field} {section}".lower()
    access = str(row.get("access") or "")
    retention = str(row.get("retention") or "")
    exports = str(row.get("exports") or "")
    description = str(row.get("description") or "")
    purpose = str(row.get("purpose") or "")
    authority = str(row.get("authority") or "")
    lowered_all = f"{lowered} {access} {description} {purpose}".lower()

    secret_terms = (
        "hashed_password",
        "totp_secret",
        "recovery_codes",
        "private_key",
        "client_secret",
        "signing key",
        "id_token",
        "code_verifier",
        "token",
        "password",
        "secrets",
    )
    auth_only = (
        "no one can read" in access.lower()
        or "auth service only" in access.lower()
        or "never" == exports.strip().lower()
    )
    pii_terms = (
        "user",
        "learner",
        "student",
        "email",
        "name",
        "account",
        "roster",
        "subject",
        "ip_address",
        "ip address",
        "personal",
        "certificate",
        "survey",
        "consent",
        "accommodation",
    )
    is_secret = any(term in lowered_all for term in secret_terms)
    is_pii = any(term in lowered_all for term in pii_terms)
    is_public = "public" in lowered and "certificate" in lowered and "verif" in lowered
    if is_public and not is_pii:
        classification = "public"
    elif is_secret or auth_only:
        classification = "restricted"
    elif is_pii or "consent" in authority.lower() or "legal" in authority.lower():
        classification = "confidential"
    else:
        classification = "internal"
    return {
        "classification": classification,
        "contains_pii": is_pii and not is_public,
        "contains_secrets": is_secret,
        "publication_safe": classification == "public",
        "retention": retention or None,
        "authority": authority or None,
        "exports": exports or None,
        "access": access or None,
        "on_deletion": row.get("on_deletion") or row.get("on deletion"),
    }


def build_bundle() -> dict[str, str]:
    versions = load_yaml(ROOT / "versions.yaml")
    manifest = load_yaml(ROOT / "curriculum-manifest.yaml")
    frameworks_map = load_yaml(ROOT / "curriculum-frameworks.yaml")
    contracts = load_yaml(DATA_DIR / "competency-contracts.yaml")
    taxonomy = load_yaml(DATA_DIR / "competency-taxonomy.yaml")
    outcomes = load_yaml(DATA_DIR / "lab-outcomes.yaml")
    opt_outs = load_yaml(DATA_DIR / "evidence-notebook-opt-outs.yaml")
    nice = load_yaml(DATA_DIR / "nice" / "lab-mappings.yaml")
    achievements = load_yaml(DATA_DIR / "achievements.yaml")
    badges = load_yaml(DATA_DIR / "badge-competencies.yaml")
    question_banks = load_yaml(DATA_DIR / "certification-question-banks.yaml")
    controls_map = load_yaml(DATA_DIR / "opengrc-control-map.yaml")
    context_fixture = load_json(ROOT / "services" / "context-service" / "fixtures" / "metadata.json")
    rotation_baseline = {
        line.strip()
        for line in (ROOT / "docs" / "flag-rotation-baseline.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }
    chapters_by_dir = chapter_lookup(manifest)
    contracts_by_lab = contracts.get("labs") or {}
    outcomes_by_lab = outcomes.get("labs") or {}
    opt_outs_by_lab = opt_outs.get("labs") or {}
    nice_by_lab = nice.get("mappings") or {}
    framework_defs = frameworks_map.get("frameworks") or []
    framework_ids = [str(item.get("id")) for item in framework_defs if item.get("id")]
    framework_set = set(framework_ids)

    # Track slug per lab folder: canonical folder-derived slug (e.g. web, linux).
    folder_slugs: dict[str, Counter] = defaultdict(Counter)
    raw_labs: list[tuple[Path, dict]] = []
    for lab_yaml in sorted(LABS_DIR.rglob("lab.yaml")):
        lab = load_yaml(lab_yaml) or {}
        if not isinstance(lab, dict):
            continue
        folder = lab_yaml.parent.parent.name
        folder_slugs[folder][normalise_slug(folder)] += 1
        raw_labs.append((lab_yaml, lab))
    folder_default = {folder: counts.most_common(1)[0][0] for folder, counts in folder_slugs.items()}
    lab_slugs = {lab_yaml.parent.name for lab_yaml, _ in raw_labs}

    controls_by_lab: dict[str, list[str]] = defaultdict(list)
    for control in controls_map.get("controls") or []:
        control_id = str(control.get("id"))
        for slug in control.get("labs") or []:
            controls_by_lab[str(slug)].append(control_id)

    labs: list[dict] = []
    workbooks_by_path: dict[str, dict] = {}
    relations: list[dict] = []
    policy_context: dict[str, dict] = {}
    nice_components: dict[str, dict] = {}
    referenced_nice: dict[str, set[str]] = defaultdict(set)

    for lab_yaml, lab in raw_labs:
        lab_dir = lab_yaml.parent
        slug = lab_dir.name
        folder = lab_dir.parent.name
        contract = contracts_by_lab.get(slug, {}) or {}
        outcome = outcomes_by_lab.get(slug, {}) or {}
        workbook_path = str(lab.get("workbook") or "")
        track_slug = folder_default.get(folder) or normalise_slug(folder)
        track_display = clean_text(contract.get("track")) or folder
        chapter_id = chapter_for_workbook(workbook_path, chapters_by_dir)
        resolved = resolve_framework(slug, chapter_id, lab, frameworks_map)
        rotation = inspect_flag_rotation(lab_dir)
        rotation_mode = str(rotation.mode or "none")
        rotation_sound = bool(rotation.sound)
        effective_flag = (
            "session_rotated" if rotation_mode != "none" and rotation_sound else "static"
        )
        if rotation_mode != "none" and not rotation_sound:
            effective_flag = "static_fallback"

        opt_out = opt_outs_by_lab.get(slug)
        if opt_out:
            evidence_policy = {
                "required": False,
                "decision": "reviewed_opt_out",
                "reason": opt_out.get("reason"),
                "reviewStatus": opt_out.get("review_status"),
                "reviewedAt": opt_out.get("reviewed_at"),
                "reviewBasis": opt_out.get("review_basis"),
            }
        else:
            evidence_policy = {
                "required": bool(lab.get("analyst_finding_required", True)),
                "decision": "notebook_required",
                "reason": None,
                "reviewStatus": "lab_metadata",
                "reviewedAt": lab.get("reviewed_at"),
                "reviewBasis": "analyst_finding_required",
            }

        nice_row = nice_by_lab.get(slug, {}) or {}
        for key in ("work_roles", "tasks", "knowledge", "skills"):
            for code in nice_row.get(key) or []:
                referenced_nice[key].add(str(code))

        manifest_path = MANIFEST_DIR / f"{slug}.yaml"
        manifest_row = load_yaml(manifest_path) if manifest_path.is_file() else {}
        solver = manifest_row.get("solver") or {}
        steps = solver.get("steps") or []
        expected_services = []
        for item in manifest_row.get("expected_services") or []:
            if isinstance(item, dict):
                expected_services.append(
                    {
                        "port": item.get("port"),
                        "protocol": item.get("protocol") or "tcp",
                    }
                )
        tools = []
        for tool in lab.get("tools") or []:
            if isinstance(tool, dict):
                tools.append(str(tool.get("name") or tool.get("id") or ""))
            else:
                tools.append(str(tool))
        tools = [item for item in dict.fromkeys(tools) if item]
        mitre = []
        for item in lab.get("mitre_attack") or []:
            if isinstance(item, dict):
                mitre.append(
                    {
                        key: item.get(key)
                        for key in ("tactic", "technique", "technique_id", "technique_name")
                        if item.get(key)
                    }
                )
        hints = lab.get("hints") or []
        hint_manifest = []
        if isinstance(hints, str):
            hints = []
        for hint in hints:
            if isinstance(hint, dict):
                hint_manifest.append(
                    {
                        "unlockAfterMinutes": hint.get("unlock_after_minutes", 0),
                        "pointCost": hint.get("point_cost", 0),
                    }
                )
            else:
                hint_manifest.append({"unlockAfterMinutes": 0, "pointCost": 0})

        controls = sorted(set(controls_by_lab.get(slug, [])))
        frameworks = sorted(set(resolved["frameworkRefs"]) & framework_set)
        competency_ids = contract.get("competency_ids") or []
        evidence = contract.get("evidence") or []
        reliability = contract.get("assessment_reliability") or {}
        contract_review = {
            "reviewStatus": contract.get("review_status"),
            "reviewedAt": clean_text(contract.get("reviewed_at")),
            "contentVersion": contract.get("content_version"),
            "assessmentCriteriaCount": count_or_value(contract.get("assessment_criteria")),
            "testStepsCount": count_or_value(contract.get("test_steps")),
            "flagRequired": contract.get("flag_required"),
            "assessmentCriteria": text_list(contract.get("assessment_criteria")),
            "evidence": evidence,
            "competencyIds": competency_ids,
            "prohibitedCollection": text_list(contract.get("prohibited_collection")),
            "assessmentReliability": reliability,
        }

        tracker_review = {
            "manifestPath": relative(manifest_path) if manifest_path.is_file() else None,
            "expectedServices": expected_services,
            "healthTimeoutSeconds": manifest_row.get("health_timeout_seconds"),
            "expectedFlagCount": manifest_row.get("expected_flag_count"),
            "expectedFlagIsPlaceholder": str(manifest_row.get("expected_flag") or "") == "{flag}",
            "stepCount": len(steps),
            "stepNames": [str(step.get("name") or "") for step in steps if isinstance(step, dict)],
            "maxMemoryMb": manifest_row.get("max_memory_mb"),
            "maxCpu": manifest_row.get("max_cpu"),
            "forbiddenNetworks": manifest_row.get("forbidden_networks") or [],
        }

        workbook_obj = None
        if workbook_path:
            workbook_obj = workbooks_by_path.get(workbook_path)
            if workbook_obj is None:
                chapter_dir = next((part for part in Path(workbook_path).parts if part in chapters_by_dir), None)
                workbook_obj = {
                    "resourceId": f"workbook:{slug}",
                    "fullyQualifiedName": f"opencyberrange.curriculum.{track_slug}.workbook.{slug}",
                    "labSlug": slug,
                    "trackSlug": track_slug,
                    "path": workbook_path,
                    "chapterId": chapter_id,
                    "chapterDirectory": chapter_dir,
                    "directoryExists": bool(chapter_dir and (WORKBOOK_DIR / chapter_dir).is_dir()),
                }
                workbooks_by_path[workbook_path] = workbook_obj

        tags = [
            {
                "tagFQN": "Classification.Restricted",
                "label": "Restricted",
                "source": "lab definitions contain assessment answer keys",
            }
        ]
        if evidence_policy["required"]:
            tags.append({"tagFQN": "EvidencePolicy.NotebookRequired", "label": "NotebookRequired"})
            tags.append({"tagFQN": "ContentFlags.TrainingData", "label": "TrainingData"})
        else:
            tags.append({"tagFQN": "EvidencePolicy.ReviewedOptOut", "label": "ReviewedOptOut"})
            tags.append({"tagFQN": "ContentFlags.TrainingData", "label": "TrainingData"})
        tags.append({"tagFQN": "ContentFlags.ContainsInfrastructureMetadata", "label": "ContainsInfrastructureMetadata"})
        tags.append({"tagFQN": "ContentFlags.AssessmentAnswerKey", "label": "AssessmentAnswerKey"})
        if contract.get("review_status") == "reviewed":
            tags.append({"tagFQN": "ReviewStatus.Reviewed", "label": "Reviewed"})
        else:
            tags.append({"tagFQN": "ReviewStatus.PendingReview", "label": "PendingReview"})
        tags.append({"tagFQN": f"FlagPosture.{ 'SessionRotated' if effective_flag == 'session_rotated' else ('RotationContractUnsound' if effective_flag == 'static_fallback' else 'Static') }"})
        for framework in frameworks:
            tags.append({"tagFQN": f"Framework.{framework}", "label": framework})

        lab_record = {
            "resourceId": f"lab:{slug}",
            "entityType": "lab",
            "name": slug,
            "displayName": clean_text(lab.get("title")) or slug,
            "fullyQualifiedName": f"opencyberrange.curriculum.{track_slug}.{slug}",
            "sourcePath": relative(lab_dir),
            "track": {"slug": track_slug, "displayName": track_display},
            "category": lab.get("category"),
            "difficulty": lab.get("difficulty"),
            "estimatedTimeMinutes": lab.get("estimated_time"),
            "description": clean_text(lab.get("description")),
            "learningOutcomes": text_list(lab.get("learning_outcomes")),
            "prerequisites": text_list(lab.get("prerequisites")),
            "mappedSkills": text_list(lab.get("mapped_skills")),
            "competencyTags": text_list(lab.get("competency_tags")),
            "primaryCompetency": resolved["primaryCompetency"],
            "frameworkRefs": frameworks,
            "measurableOutcome": resolved["measurableOutcome"],
            "visibility": lab.get("visibility"),
            "owner": clean_text(lab.get("owner")) or "OpenCyberRange Curriculum",
            "contentVersion": lab.get("content_version"),
            "reviewStatus": lab.get("review_status"),
            "reviewedAt": clean_text(lab.get("reviewed_at")),
            "difficultyEvidence": {
                "quality": lab.get("difficulty_evidence_quality"),
                "source": lab.get("difficulty_evidence_source"),
                "reviewedAt": clean_text(lab.get("difficulty_evidence_reviewed_at")),
                "sample": lab.get("difficulty_evidence_sample"),
            },
            "assessment": {
                "analystFindingRequired": bool(lab.get("analyst_finding_required")),
                "evidenceRequired": text_list(lab.get("evidence_required")),
                "reportQuestions": text_list(lab.get("report_questions")),
                "defensiveSkills": text_list(lab.get("defensive_skills")),
                "learningConcepts": text_list(lab.get("learning_concepts")),
                "assessmentCriteria": text_list(lab.get("assessment_criteria")),
                "hints": {"count": len(hint_manifest), "stages": hint_manifest},
                "hintCount": len(hint_manifest),
            },
            "contract": contract_review,
            "evidenceNotebook": evidence_policy,
            "nice": {
                "reviewStatus": nice_row.get("review_status"),
                "confidence": nice_row.get("confidence"),
                "source": nice_row.get("source"),
                "reviewedAt": clean_text(nice_row.get("reviewed_at")),
                "workRoles": nice_row.get("work_roles") or [],
                "tasks": nice_row.get("tasks") or [],
                "knowledge": nice_row.get("knowledge") or [],
                "skills": nice_row.get("skills") or [],
            },
            "tester": tracker_review,
            "workbook": workbook_obj,
            "controls": controls,
            "frameworks": frameworks,
            "flagPosture": {
                "rotationMode": rotation_mode,
                "rotationSound": rotation_sound,
                "knownUnsoundBaseline": slug in rotation_baseline,
                "effective": effective_flag,
                "renderContract": bool(lab.get("flag_path") or lab.get("flag_command")),
                "staticValueExported": False,
            },
            "coverage": {
                "definition": True,
                "manifest": manifest_path.is_file(),
                "contract": bool(contract),
                "outcome": bool(outcome),
                "workbook": bool(workbook_obj),
                "niceMapping": bool(nice_row),
                "evidencePolicy": bool(opt_out) or bool(lab.get("analyst_finding_required", True)),
                "frameworkMap": bool(resolved["primaryCompetency"]) and bool(frameworks),
                "controlMapping": bool(controls),
            },
            "tags": tags,
        }
        labs.append(lab_record)

        # Relations for lineage/reporting.
        relations.append({"from": f"lab:{slug}", "to": f"track:{track_slug}", "type": "BELONGS_TO"})
        for framework in frameworks:
            relations.append({"from": f"lab:{slug}", "to": f"framework:{framework}", "type": "ALIGNED_TO_FRAMEWORK"})
        if resolved["primaryCompetency"]:
            relations.append(
                {
                    "from": f"lab:{slug}",
                    "to": f"learning-competency:{resolved['primaryCompetency']}",
                    "type": "PRIMARY_COMPETENCY",
                }
            )
        for prerequisite in text_list(lab.get("prerequisites")):
            if prerequisite in lab_slugs:
                relations.append({"from": f"lab:{slug}", "to": f"lab:{prerequisite}", "type": "HAS_PREREQUISITE"})
        if workbook_obj:
            relations.append(
                {
                    "from": f"lab:{slug}",
                    "to": workbook_obj["resourceId"],
                    "type": "HAS_WORKBOOK",
                    "properties": {"chapterId": chapter_id},
                }
            )
        relations.append({"from": f"lab:{slug}", "to": f"contract:{slug}", "type": "HAS_ASSESSMENT_CONTRACT"})
        relations.append({"from": f"lab:{slug}", "to": f"manifest:{slug}", "type": "HAS_TESTER_MANIFEST"})
        for item in competency_ids:
            if isinstance(item, dict) and item.get("id"):
                relations.append(
                    {
                        "from": f"lab:{slug}",
                        "to": f"competency:{item['id']}",
                        "type": "COVERS_COMPETENCY",
                        "properties": {"weight": item.get("weight")},
                    }
                )
        for nice_type, codes in (
            ("workRole", nice_row.get("work_roles") or []),
            ("task", nice_row.get("tasks") or []),
            ("knowledge", nice_row.get("knowledge") or []),
            ("skill", nice_row.get("skills") or []),
        ):
            for code in codes:
                relations.append(
                    {
                        "from": f"lab:{slug}",
                        "to": f"nice:{code}",
                        "type": "MAPPED_TO_NICE",
                        "properties": {"componentType": nice_type},
                    }
                )
        for control in controls:
            relations.append({"from": f"lab:{slug}", "to": f"control:{control}", "type": "SUPPORTS_CONTROL"})

        # Policy context metadata for the context service adapter.
        framework_labels = [item.lower() for item in frameworks]
        base_controls = controls
        policy_context[f"lab:{slug}"] = {
            "classification": "restricted",
            "owner": "curriculum",
            "steward": "curriculum",
            "contains_pii": False,
            "contains_phi": False,
            "contains_pci": False,
            "contains_infrastructure_metadata": True,
            "contains_assessment_answer_key": True,
            "contains_secrets": False,
            "publication_safe": False,
            "jurisdiction": "canada",
            "retention": "curriculum lifetime",
            "frameworks": framework_labels,
            "controls": base_controls,
            "training_data": True,
        }
        if workbook_obj:
            policy_context[f"workbook:{slug}"] = {
                "classification": "internal",
                "owner": "curriculum",
                "steward": "curriculum",
                "contains_pii": False,
                "contains_phi": False,
                "contains_pci": False,
                "contains_infrastructure_metadata": False,
                "contains_assessment_answer_key": False,
                "contains_secrets": False,
                "publication_safe": True,
                "jurisdiction": "canada",
                "retention": "curriculum lifetime",
                "frameworks": framework_labels,
                "controls": base_controls,
                "training_data": True,
            }
        policy_context[f"manifest:{slug}"] = {
            "classification": "restricted",
            "owner": "curriculum",
            "steward": "curriculum",
            "contains_pii": False,
            "contains_phi": False,
            "contains_pci": False,
            "contains_infrastructure_metadata": True,
            "contains_assessment_answer_key": True,
            "contains_secrets": False,
            "publication_safe": False,
            "jurisdiction": "canada",
            "retention": "curriculum lifetime",
            "frameworks": framework_labels,
            "controls": base_controls,
            "training_data": True,
        }
        policy_context[f"contract:{slug}"] = {
            "classification": "confidential",
            "owner": "curriculum",
            "steward": "curriculum",
            "contains_pii": False,
            "contains_phi": False,
            "contains_pci": False,
            "contains_infrastructure_metadata": False,
            "contains_assessment_answer_key": False,
            "contains_secrets": False,
            "publication_safe": False,
            "jurisdiction": "canada",
            "retention": "curriculum lifetime",
            "frameworks": framework_labels,
            "controls": base_controls,
            "training_data": True,
        }

    # NICE official snapshot: resolve every referenced code to its statement.
    snapshot = json.loads(gzip.open(DATA_DIR / "nice" / "nice-v2.2.0.json.gz", "rt", encoding="utf-8").read())
    elements = snapshot.get("elements") or []
    if isinstance(elements, dict):
        elements = elements.get("elements") or elements.get("data") or []
    element_by_code = {
        str(item.get("element_identifier")): item
        for item in elements
        if isinstance(item, dict) and item.get("element_identifier")
    }
    nice_terms = []
    for kind, codes in sorted(referenced_nice.items()):
        element_type = {"work_roles": "work_role", "tasks": "task", "knowledge": "knowledge", "skills": "skill"}[kind]
        for code in sorted(codes):
            item = element_by_code.get(code)
            nice_terms.append(
                {
                    "resourceId": f"nice:{code}",
                    "name": code,
                    "displayName": (item.get("title") if item else code) or code,
                    "description": (item.get("text") if item else "Referenced NICE code") or "",
                    "componentType": item.get("element_type") if item else element_type,
                    "source": "NICE Framework v2.2.0",
                    "presentInSnapshot": item is not None,
                }
            )

    # Glossary terms: domains, categories, competencies, tracks, frameworks, controls, NICE.
    glossary_terms: list[dict] = []
    for domain in taxonomy.get("domains") or []:
        domain_id = str(domain.get("id"))
        glossary_terms.append(
            {
                "resourceId": f"competency-domain:{domain_id}",
                "name": domain_id,
                "displayName": domain.get("label") or domain_id,
                "termType": "competency_domain",
                "description": clean_text(domain.get("description")) or "",
                "parent": None,
                "fqn": f"{GLOSSARY_NAME}.{domain_id}",
            }
        )
        for category in domain.get("categories") or []:
            category_id = str(category.get("id"))
            glossary_terms.append(
                {
                    "resourceId": f"competency-category:{category_id}",
                    "name": category_id,
                    "displayName": category.get("label") or category_id,
                    "termType": "competency_category",
                    "description": clean_text(category.get("description")) or "",
                    "parent": domain_id,
                    "fqn": f"{GLOSSARY_NAME}.{domain_id}.{category_id}",
                }
            )
            for competency in category.get("competencies") or []:
                comp_id = str(competency.get("id"))
                glossary_terms.append(
                    {
                        "resourceId": f"competency:{comp_id}",
                        "name": comp_id,
                        "displayName": competency.get("name") or comp_id,
                        "termType": "competency",
                        "description": clean_text(
                            competency.get("description")
                            or competency.get("definition")
                            or competency.get("name")
                        )
                        or "",
                        "parent": category_id,
                        "fqn": f"{GLOSSARY_NAME}.{domain_id}.{category_id}.{comp_id}",
                    }
                )
    for item in frameworks_map.get("competencies") or []:
        cid = str(item.get("id"))
        glossary_terms.append(
            {
                "resourceId": f"learning-competency:{cid}",
                "name": cid,
                "displayName": item.get("name") or cid,
                "termType": "learning_competency",
                "description": clean_text(item.get("description")) or "",
                "parent": "LearningCompetencies",
                "fqn": f"{GLOSSARY_NAME}.Competency.{cid}",
            }
        )
    for framework in framework_defs:
        fid = str(framework.get("id"))
        glossary_terms.append(
            {
                "resourceId": f"framework:{fid}",
                "name": fid,
                "displayName": framework.get("name") or fid,
                "termType": "framework",
                "description": " ".join(
                    part
                    for part in [
                        clean_text(framework.get("purpose")),
                        f"Version: {framework.get('version')}" if framework.get("version") else None,
                        f"URL: {framework.get('url')}" if framework.get("url") else None,
                    ]
                    if part
                ),
                "parent": None,
                "fqn": f"{GLOSSARY_NAME}.{fid}",
            }
        )
    for control in controls_map.get("controls") or []:
        control_id = str(control.get("id"))
        glossary_terms.append(
            {
                "resourceId": f"control:{control_id}",
                "name": control_id,
                "displayName": control.get("name") or control_id,
                "termType": "control",
                "description": clean_text(control.get("goal")) or "",
                "parent": "OpenGRC",
                "source": "OpenGRC training-to-control proposal",
                "fqn": f"{GLOSSARY_NAME}.{control_id}",
            }
        )
    glossary_terms.extend(
        {
            "resourceId": item["resourceId"],
            "name": item["name"],
            "displayName": item["displayName"],
            "termType": f"nice_{item['componentType']}",
            "description": item["description"],
            "parent": "NICE v2.2.0",
            "source": item["source"],
            "fqn": f"{GLOSSARY_NAME}.NICE.{item['name']}",
        }
        for item in nice_terms
    )

    # Track/curriculum records.
    track_counts: dict[str, dict] = {}
    for lab in labs:
        slug = lab["track"]["slug"]
        row = track_counts.setdefault(
            slug,
            {
                "resourceId": f"track:{slug}",
                "name": slug,
                "displayName": lab["track"]["displayName"],
                "labs": 0,
                "workbookMappedLabs": 0,
                "contractsReviewed": 0,
                "contractsPending": 0,
                "notebookRequired": 0,
                "reviewedOptOut": 0,
                "sessionRotated": 0,
                "effectiveStatic": 0,
            },
        )
        row["labs"] += 1
        row["workbookMappedLabs"] += 1 if lab["workbook"] else 0
        if lab["contract"]["reviewStatus"] == "reviewed":
            row["contractsReviewed"] += 1
        else:
            row["contractsPending"] += 1
        row["notebookRequired"] += 1 if lab["evidenceNotebook"]["required"] else 0
        row["reviewedOptOut"] += 0 if lab["evidenceNotebook"]["required"] else 1
        if lab["flagPosture"]["effective"] == "session_rotated":
            row["sessionRotated"] += 1
        else:
            row["effectiveStatic"] += 1

    curriculum_tracks = []
    manifest_track_by_id = {str(t.get("id")): t for t in manifest.get("tracks") or []}
    for slug, row in sorted(track_counts.items()):
        manifest_id = TRACK_MANIFEST_ID.get(slug, slug)
        manifest_track = manifest_track_by_id.get(manifest_id) or {}
        curriculum_tracks.append(
            {
                **row,
                "curriculumManifestId": manifest_id if manifest_track else None,
                "audience": manifest_track.get("audience"),
                "difficulty": manifest_track.get("difficulty"),
                "status": manifest_track.get("status"),
                "prerequisites": manifest_track.get("prerequisites") or [],
                "requiredEnvironment": manifest_track.get("required_environment"),
                "chapters": [
                    {
                        "id": chapter.get("id"),
                        "directory": chapter.get("directory"),
                        "displayName": chapter.get("display_name"),
                        "difficulty": chapter.get("difficulty"),
                        "prerequisites": chapter.get("prerequisites") or [],
                        "exercises": chapter.get("exercises"),
                        "estimatedMinutes": chapter.get("estimated_minutes"),
                        "status": chapter.get("status"),
                    }
                    for chapter in manifest_track.get("chapters") or []
                ],
            }
        )

    for row in curriculum_tracks:
        glossary_terms.append(
            {
                "resourceId": row["resourceId"],
                "name": row["name"],
                "displayName": row["displayName"],
                "termType": "track",
                "description": clean_text(row.get("audience")) or f"{row['displayName']} curriculum track",
                "parent": "Tracks",
                "fqn": f"{GLOSSARY_NAME}.Track.{row['name']}",
            }
        )

    badges_list = []
    for badge_key, badge in (badges.get("badges") or {}).items():
        raw_track = str(badge.get("track_slug") or "")
        badges_list.append(
            {
                "resourceId": f"badge:{badge_key}",
                "name": badge_key,
                "trackSlug": LEGACY_TRACK_SLUG.get(raw_track, raw_track),
                "levelNumber": badge.get("level_number"),
                "labs": badge.get("labs") or [],
                "competencies": badge.get("competencies") or [],
            }
        )
        for slug in badge.get("labs") or []:
            relations.append({"from": f"badge:{badge_key}", "to": f"lab:{slug}", "type": "REQUIRES_LAB"})
        for comp in badge.get("competencies") or []:
            relations.append({"from": f"badge:{badge_key}", "to": f"competency:{comp}", "type": "VALIDATES_COMPETENCY"})

    achievements_list = []
    for item in achievements.get("achievements") or []:
        if not isinstance(item, dict):
            continue
        key = str(item.get("key") or item.get("title") or "achievement")
        achievements_list.append(
            {
                "resourceId": f"achievement:{key}",
                "name": key,
                "displayName": item.get("title") or key,
                "marker": item.get("marker"),
                "tradition": item.get("tradition"),
                "category": item.get("category"),
                "tier": item.get("tier"),
                "status": item.get("status"),
                "rule": item.get("rule"),
                "clue": item.get("clue"),
                "earnedMessage": item.get("earned_message"),
                "requires": item.get("requires") or [],
                "chain": item.get("chain"),
                "stage": item.get("stage"),
            }
        )
        for requirement in item.get("requires") or []:
            if isinstance(requirement, str):
                relations.append(
                    {
                        "from": f"achievement:{key}",
                        "to": f"achievement:{requirement}",
                        "type": "REQUIRES_ACHIEVEMENT",
                    }
                )
        glossary_terms.append(
            {
                "resourceId": f"achievement:{key}",
                "name": key,
                "displayName": item.get("title") or key,
                "termType": "achievement",
                "description": clean_text(item.get("earned_message") or item.get("clue")) or "",
                "parent": item.get("tradition") or "Achievements",
                "fqn": f"{GLOSSARY_NAME}.Achievement.{key}",
            }
        )

    rubrics = []
    rubric_dir = DATA_DIR / "rubrics"
    for rubric_path in sorted(rubric_dir.glob("*.yaml")):
        rubric_data = load_yaml(rubric_path)
        if isinstance(rubric_data, dict):
            rubric_name = str(rubric_data.get("rubric") or rubric_path.stem)
            rubrics.append(
                {
                    "resourceId": f"rubric:{rubric_name}",
                    "name": rubric_name,
                    "displayName": rubric_data.get("title") or rubric_name,
                    "version": rubric_data.get("version"),
                    "description": clean_text(rubric_data.get("description")),
                    "evidenceTypes": rubric_data.get("evidence_types") or [],
                    "criteria": rubric_data.get("criteria") or [],
                    "sourcePath": relative(rubric_path),
                }
            )
            policy_context[f"rubric:{rubric_name}"] = {
                "classification": "internal",
                "owner": "curriculum",
                "steward": "curriculum",
                "contains_pii": False,
                "contains_phi": False,
                "contains_pci": False,
                "contains_infrastructure_metadata": False,
                "contains_assessment_answer_key": False,
                "contains_secrets": False,
                "publication_safe": True,
                "jurisdiction": "canada",
                "retention": "curriculum lifetime",
                "frameworks": [],
                "controls": [],
                "training_data": True,
            }

    question_bank_summary = []
    total_questions = 0
    for pathway in question_banks.get("pathways") or []:
        questions = pathway.get("questions") or []
        total_questions += len(questions)
        domains = pathway.get("domains") or []
        pathway_tracks = [
            LEGACY_TRACK_SLUG.get(str(item), str(item))
            for item in (pathway.get("tracks") or [])
        ]
        question_bank_summary.append(
            {
                "resourceId": f"quiz:{pathway.get('id')}",
                "id": pathway.get("id"),
                "name": pathway.get("name"),
                "code": pathway.get("code"),
                "exam": pathway.get("exam") or {},
                "tracks": pathway_tracks,
                "domains": domains,
                "questionCount": len(questions),
                "careers": sorted({str(q.get("career")) for q in questions if q.get("career")}),
                "competencies": pathway.get("competencies") or [],
                "url": pathway.get("url"),
                "objectivesUrl": pathway.get("objectives_url"),
            }
        )
        policy_context[f"quiz:{pathway.get('id')}"] = {
            "classification": "restricted",
            "owner": "curriculum",
            "steward": "curriculum",
            "contains_pii": False,
            "contains_phi": False,
            "contains_pci": False,
            "contains_infrastructure_metadata": False,
            "contains_assessment_answer_key": True,
            "contains_secrets": False,
            "publication_safe": False,
            "jurisdiction": "canada",
            "retention": "curriculum lifetime",
            "frameworks": [],
            "controls": [],
            "training_data": True,
        }
        for track_slug in pathway_tracks:
            relations.append({"from": f"quiz:{pathway.get('id')}", "to": f"track:{track_slug}", "type": "COVERS_TRACK"})
        glossary_terms.append(
            {
                "resourceId": f"quiz:{pathway.get('id')}",
                "name": str(pathway.get("id")),
                "displayName": pathway.get("name") or str(pathway.get("id")),
                "termType": "quiz_pathway",
                "description": f"{len(questions)}-question practice pathway"
                + (f" ({pathway.get('code')})" if pathway.get("code") else ""),
                "parent": "QuizPathways",
                "fqn": f"{GLOSSARY_NAME}.QuizPathway.{pathway.get('id')}",
            }
        )

    # Data dictionary records + compliance metadata.
    tables = parse_markdown_tables(ROOT / "docs" / "DATA-DICTIONARY.md")
    data_fields = []
    data_tables: dict[str, list[dict]] = defaultdict(list)
    for table in tables:
        section = table["section"]
        headers = table["headers"]
        if "field" not in headers:
            continue
        for row in table["rows"]:
            raw_field = str(row.get("field") or "").strip("` ")
            if not raw_field:
                continue
            parts = [part.strip(" `") for part in raw_field.split(",") if part.strip(" `")]
            prefix = parts[0].split(".", 1)[0] if parts and "." in parts[0] else "derived"
            for part in parts:
                if "." in part:
                    field_name = part
                    prefix = part.split(".", 1)[0]
                else:
                    field_name = f"{prefix}.{part}"
                column = field_name.split(".", 1)[1] if "." in field_name else field_name
                policy = derive_field_policy(field_name, row, section)
                record = {
                    "resourceId": f"data-field:{field_name}",
                    "section": section,
                    "field": field_name,
                    "table": prefix,
                    "description": row.get("description"),
                    "purpose": row.get("purpose"),
                    "authority": row.get("authority"),
                    "retention": row.get("retention"),
                    "access": row.get("access"),
                    "exports": row.get("exports"),
                    "onDeletion": row.get("on_deletion"),
                    "classification": policy["classification"],
                    "containsPii": policy["contains_pii"],
                    "containsSecrets": policy["contains_secrets"],
                    "publicationSafe": policy["publication_safe"],
                }
                data_fields.append(record)
                data_tables[prefix].append(
                    {
                        "name": column,
                        "field": field_name,
                        "description": record["description"],
                        "purpose": record["purpose"],
                        "authority": record["authority"],
                        "retention": record["retention"],
                        "access": record["access"],
                        "exports": record["exports"],
                        "onDeletion": record["onDeletion"],
                        "classification": record["classification"],
                        "containsPii": record["containsPii"],
                        "containsSecrets": record["containsSecrets"],
                        "publicationSafe": record["publicationSafe"],
                    }
                )
    for key in sorted(data_tables):
        policy_context[f"data-table:{key}"] = {
            "classification": "confidential"
            if any(item["containsPii"] or item["containsSecrets"] for item in data_tables[key])
            else "internal",
            "owner": "platform",
            "steward": "privacy",
            "contains_pii": any(item["containsPii"] for item in data_tables[key]),
            "contains_phi": False,
            "contains_pci": any("pci" in str(item.get("description") or "").lower() for item in data_tables[key]),
            "contains_infrastructure_metadata": key in {"badges", "cleanroom_sessions"},
            "contains_assessment_answer_key": key in {"certification_question_banks", "quiz_attempts", "practice_sessions"},
            "contains_secrets": any(item["containsSecrets"] for item in data_tables[key]),
            "publication_safe": False,
            "jurisdiction": "canada",
            "retention": "per data dictionary",
            "frameworks": ["pipeda", "nist"],
            "controls": ["PR.DS-01"],
            "training_data": False,
        }

    # Goals/outcomes coverage & contracts lists.
    contract_items = []
    for slug in sorted(contracts_by_lab):
        contract = contracts_by_lab[slug] or {}
        contract_items.append(
            {
                "resourceId": f"contract:{slug}",
                "name": slug,
                "track": contract.get("track"),
                "difficulty": contract.get("difficulty"),
                "expectedDurationMinutes": contract.get("expected_duration_minutes"),
                "prerequisites": contract.get("prerequisites") or [],
                "workbook": contract.get("workbook"),
                "competencyIds": contract.get("competency_ids") or [],
                "evidence": contract.get("evidence") or [],
                "prohibitedCollection": contract.get("prohibited_collection") or [],
                "assessmentReliability": contract.get("assessment_reliability") or {},
                "reviewStatus": contract.get("review_status"),
                "reviewedAt": clean_text(contract.get("reviewed_at")),
                "contentVersion": contract.get("content_version"),
                "flagRequired": contract.get("flag_required"),
                "testStepsCount": count_or_value(contract.get("test_steps")),
                "assessmentCriteria": contract.get("assessment_criteria") or [],
            }
        )

    # Controls.
    controls_list = []
    for control in controls_map.get("controls") or []:
        cid = str(control.get("id"))
        controls_list.append(
            {
                "resourceId": f"control:{cid}",
                "id": cid,
                "name": control.get("name"),
                "goal": control.get("goal"),
                "labs": control.get("labs") or [],
                "labCount": len(control.get("labs") or []),
                "catalogueOwner": controls_map.get("catalogue_owner"),
                "status": controls_map.get("status"),
            }
        )

    # Preserve existing context-service fixture entries that are not generated.
    for key, value in context_fixture.items():
        if key not in policy_context:
            policy_context[key] = value

    # Track assets also present as relations targets; add labels to policy context.
    for row in curriculum_tracks:
        slug = row["name"]
        policy_context[f"track:{slug}"] = {
            "classification": "internal",
            "owner": "curriculum",
            "steward": "curriculum",
            "contains_pii": False,
            "contains_phi": False,
            "contains_pci": False,
            "contains_infrastructure_metadata": False,
            "contains_assessment_answer_key": False,
            "contains_secrets": False,
            "publication_safe": True,
            "jurisdiction": "canada",
            "retention": "curriculum lifetime",
            "frameworks": [],
            "controls": [],
            "training_data": True,
        }
    for achievement in achievements_list:
        policy_context[achievement["resourceId"]] = {
            "classification": "internal",
            "owner": "curriculum",
            "steward": "curriculum",
            "contains_pii": False,
            "contains_phi": False,
            "contains_pci": False,
            "contains_infrastructure_metadata": False,
            "contains_assessment_answer_key": False,
            "contains_secrets": False,
            "publication_safe": True,
            "jurisdiction": "canada",
            "retention": "curriculum lifetime",
            "frameworks": [],
            "controls": [],
            "training_data": True,
        }
    for control in controls_list:
        policy_context[control["resourceId"]] = {
            "classification": "internal",
            "owner": "grc",
            "steward": "grc",
            "contains_pii": False,
            "contains_phi": False,
            "contains_pci": False,
            "contains_infrastructure_metadata": False,
            "contains_assessment_answer_key": False,
            "contains_secrets": False,
            "publication_safe": True,
            "jurisdiction": "canada",
            "retention": "control catalogue lifetime",
            "frameworks": ["nist"],
            "controls": [control["id"]],
            "training_data": True,
        }

    # Summary aggregates.
    by_track = curriculum_tracks
    by_difficulty = Counter(lab["difficulty"] for lab in labs)
    by_category = Counter(lab["category"] for lab in labs)
    flag_modes = Counter(lab["flagPosture"]["effective"] for lab in labs)
    evidence_counts = Counter(lab["evidenceNotebook"]["decision"] for lab in labs)
    contract_counts = Counter(lab["contract"]["reviewStatus"] for lab in labs)
    frameworks_count = Counter()
    for lab in labs:
        for item in lab["frameworks"]:
            frameworks_count[item] += 1
    controls_count = Counter()
    for lab in labs:
        for item in lab["controls"]:
            controls_count[item] += 1
    nice_components_total = len(nice_terms)
    summary = {
        "labs": len(labs),
        "tracks": len(track_counts),
        "workbooks": len(workbooks_by_path),
        "competencyContracts": len(contract_items),
        "competencyContractStatus": dict(sorted(contract_counts.items())),
        "competencyDomains": len([t for t in glossary_terms if t["termType"] == "competency_domain"]),
        "competencies": len([t for t in glossary_terms if t["termType"] == "competency"]),
        "learningCompetencies": len(frameworks_map.get("competencies") or []),
        "frameworks": len(framework_defs),
        "frameworkUsage": dict(sorted(frameworks_count.items())),
        "achievements": len(achievements_list),
        "badges": len(badges_list),
        "quizPathways": len(question_bank_summary),
        "quizQuestions": total_questions,
        "rubrics": len(rubrics),
        "niceTerms": nice_components_total,
        "controls": len(controls_list),
        "controlLabMappings": sum(len(c["labs"]) for c in controls_list),
        "controlUsage": dict(sorted(controls_count.items())),
        "evidencePolicy": dict(sorted(evidence_counts.items())),
        "flagPosture": dict(sorted(flag_modes.items())),
        "difficulty": dict(sorted(by_difficulty.items())),
        "category": dict(sorted(by_category.items())),
        "dataDictionaryFields": len(data_fields),
        "dataDictionaryTables": len(data_tables),
        "relations": len(relations),
        "policyContextResources": len(policy_context),
        "byTrack": [
            {
                "slug": row["name"],
                "displayName": row["displayName"],
                "labs": row["labs"],
                "workbookMappedLabs": row["workbookMappedLabs"],
                "contractsReviewed": row["contractsReviewed"],
                "contractsPending": row["contractsPending"],
                "notebookRequired": row["notebookRequired"],
                "reviewedOptOut": row["reviewedOptOut"],
                "sessionRotated": row["sessionRotated"],
                "effectiveStatic": row["effectiveStatic"],
            }
            for row in curriculum_tracks
        ],
    }

    # Tags and custom-property definitions.
    classifications = [
        {
            "name": "Classification",
            "description": "Data handling classification used by the metadata policy-context contract.",
            "mutuallyExclusive": True,
            "tags": [
                {"name": "Public", "description": "Reviewed content safe for public release."},
                {"name": "Internal", "description": "Internal teaching or platform content; not a secret."},
                {"name": "Confidential", "description": "Restricted business, assessment, or personal context."},
                {"name": "Restricted", "description": "Answer keys, secrets, or restricted operational data."},
            ],
        },
        {
            "name": "ContentFlags",
            "description": "Sensitivity and handling flags. Booleans in policy-context are authoritative.",
            "mutuallyExclusive": False,
            "tags": [
                {"name": "ContainsPII", "description": "Contains or describes personal information."},
                {"name": "AssessmentAnswerKey", "description": "Contains flags or expected assessment answers."},
                {"name": "ContainsInfrastructureMetadata", "description": "Contains hostnames, addresses, ports, or topology."},
                {"name": "ContainsSecrets", "description": "Contains credentials, tokens, or private keys."},
                {"name": "TrainingData", "description": "Synthetic teaching data, not production learner records."},
                {"name": "PublicationSafe", "description": "Reviewed and redacted for publication."},
            ],
        },
        {
            "name": "ReviewStatus",
            "description": "Human or automated review state.",
            "mutuallyExclusive": True,
            "tags": [
                {"name": "Reviewed", "description": "Reviewed by a human owner."},
                {"name": "PendingReview", "description": "Awaiting human review or SME attestation."},
                {"name": "BaselineDerived", "description": "Derived baseline contract awaiting SME review."},
                {"name": "Provisional", "description": "Provisional mapping; use as context, not evidence."},
                {"name": "ReviewedOptOut", "description": "Reviewed evidence-notebook opt-out."},
            ],
        },
        {
            "name": "EvidencePolicy",
            "description": "Evidence-notebook classification for a lab.",
            "mutuallyExclusive": True,
            "tags": [
                {"name": "NotebookRequired", "description": "Analyst evidence notebook is required."},
                {"name": "ReviewedOptOut", "description": "Reviewed opt-out recorded with a reason."},
            ],
        },
        {
            "name": "FlagPosture",
            "description": "Flag rotation posture. Values are never exported.",
            "mutuallyExclusive": True,
            "tags": [
                {"name": "SessionRotated", "description": "Per-session rotation is sound and effective."},
                {"name": "Static", "description": "Static lab flag; track for Release 6 rotation."},
                {"name": "RotationContractUnsound", "description": "Known baseline exception; runtime falls back to static."},
            ],
        },
        {
            "name": "Framework",
            "description": "Selective curriculum framework alignment.",
            "mutuallyExclusive": False,
            "tags": [
                {"name": fid, "description": str(next((f.get("name") for f in framework_defs if f.get("id") == fid), fid))}
                for fid in framework_ids
            ],
        },
    ]
    custom_properties = {
        "lab": [
            {"name": "slug", "type": "string", "description": "Stable lab slug."},
            {"name": "trackSlug", "type": "string", "description": "Curriculum track slug."},
            {"name": "difficulty", "type": "string", "description": "beginner, intermediate, advanced, or expert."},
            {"name": "estimatedTimeMinutes", "type": "integer", "description": "Estimated completion time."},
            {"name": "owner", "type": "string", "description": "Content owner."},
            {"name": "contentVersion", "type": "string", "description": "Lab metadata content version."},
            {"name": "reviewStatus", "type": "string", "description": "Lab review status."},
            {"name": "contractReviewStatus", "type": "string", "description": "Competency contract review status."},
            {"name": "evidencePolicy", "type": "string", "description": "notebook_required or reviewed_opt_out."},
            {"name": "flagEffective", "type": "string", "description": "session_rotated, static, or static_fallback."},
            {"name": "flagRotationMode", "type": "string", "description": "render, topology, env, or none."},
            {"name": "flagRotationSound", "type": "boolean", "description": "Whether rotation contract is sound."},
            {"name": "hasManifest", "type": "boolean", "description": "Tester manifest exists."},
            {"name": "hasContract", "type": "boolean", "description": "Competency contract exists."},
            {"name": "hasWorkbook", "type": "boolean", "description": "Workbook mapping exists."},
            {"name": "hasNiceMapping", "type": "boolean", "description": "NICE mapping exists."},
            {"name": "niceReviewStatus", "type": "string", "description": "provisional or reviewed."},
            {"name": "analystFindingRequired", "type": "boolean", "description": "Evidence notebook required."},
            {"name": "hintCount", "type": "integer", "description": "Number of staged hints."},
            {"name": "controlCount", "type": "integer", "description": "Mapped OpenGRC controls."},
            {"name": "competencyIds", "type": "string", "description": "JSON list of competency IDs and weights."},
            {"name": "frameworks", "type": "string", "description": "JSON list of framework IDs."},
            {"name": "mitreAttack", "type": "string", "description": "JSON list of ATT&CK mappings."},
            {"name": "tools", "type": "string", "description": "JSON list of tools if declared."},
            {"name": "prerequisites", "type": "string", "description": "JSON list of prerequisite slugs."},
            {"name": "controls", "type": "string", "description": "JSON list of OpenGRC control IDs."},
        ],
        "workbook": [
            {"name": "labSlug", "type": "string", "description": "Lab slug."},
            {"name": "trackSlug", "type": "string", "description": "Track slug."},
            {"name": "path", "type": "string", "description": "Wiki workbook path."},
            {"name": "chapterId", "type": "string", "description": "Curriculum chapter ID."},
            {"name": "directoryExists", "type": "boolean", "description": "Workbook chapter directory exists."},
        ],
        "contract": [
            {"name": "labSlug", "type": "string", "description": "Lab slug."},
            {"name": "track", "type": "string", "description": "Track display name."},
            {"name": "reviewStatus", "type": "string", "description": "Contract review status."},
            {"name": "reviewedAt", "type": "string", "description": "Review date."},
            {"name": "contentVersion", "type": "string", "description": "Contract content version."},
            {"name": "competencyIds", "type": "string", "description": "JSON competency weights."},
            {"name": "evidence", "type": "string", "description": "JSON evidence model."},
            {"name": "assessmentReliability", "type": "string", "description": "JSON reliability metadata."},
            {"name": "prohibitedCollection", "type": "string", "description": "JSON prohibited collection list."},
            {"name": "flagRequired", "type": "boolean", "description": "Whether a flag is required."},
            {"name": "testStepsCount", "type": "integer", "description": "Contract test step count."},
            {"name": "assessmentCriteriaCount", "type": "integer", "description": "Assessment criteria count."},
        ],
        "quiz_pathway": [
            {"name": "pathwayId", "type": "string", "description": "Pathway slug."},
            {"name": "code", "type": "string", "description": "Certification code."},
            {"name": "questionCount", "type": "integer", "description": "Questions in the bank."},
            {"name": "tracks", "type": "string", "description": "JSON track list."},
            {"name": "domains", "type": "string", "description": "JSON domain weights."},
            {"name": "careers", "type": "string", "description": "JSON career list."},
            {"name": "competencies", "type": "string", "description": "JSON competency list."},
        ],
        "data_dictionary_field": [
            {"name": "section", "type": "string", "description": "Data dictionary section."},
            {"name": "field", "type": "string", "description": "table.column or derived metric."},
            {"name": "table", "type": "string", "description": "Table or derived namespace."},
            {"name": "authority", "type": "string", "description": "Processing authority."},
            {"name": "retention", "type": "string", "description": "Retention rule."},
            {"name": "access", "type": "string", "description": "Who can view the field."},
            {"name": "exports", "type": "string", "description": "Exports that can include the field."},
            {"name": "onDeletion", "type": "string", "description": "Deletion outcome."},
            {"name": "classification", "type": "string", "description": "Derived classification; review before relying on it."},
            {"name": "containsPii", "type": "boolean", "description": "Derived PII indicator."},
            {"name": "containsSecrets", "type": "boolean", "description": "Derived secret indicator."},
            {"name": "publicationSafe", "type": "boolean", "description": "Derived publication-safe indicator."},
        ],
        "achievement": [
            {"name": "key", "type": "string", "description": "Achievement key."},
            {"name": "tier", "type": "string", "description": "Achievement tier."},
            {"name": "category", "type": "string", "description": "Achievement category."},
            {"name": "status", "type": "string", "description": "Achievement status."},
            {"name": "rule", "type": "string", "description": "Achievement rule."},
        ],
        "control": [
            {"name": "id", "type": "string", "description": "OpenGRC control id."},
            {"name": "name", "type": "string", "description": "Control name."},
            {"name": "goal", "type": "string", "description": "Control goal."},
            {"name": "labCount", "type": "integer", "description": "Number of mapped labs."},
        ],
    }

    # Bundle files.
    manifest_doc = {
        "bundle": BUNDLE_NAME,
        "schema_version": SCHEMA_VERSION,
        "generator": "scripts/export-openmetadata.py",
        "product": {
            "name": versions.get("platform", {}).get("name"),
            "release": versions.get("release", {}).get("version"),
            "releaseDate": versions.get("release", {}).get("date"),
            "platformVersion": versions.get("platform", {}).get("version"),
            "edition": "Community / Academic",
            "license": "PolyForm Noncommercial License 1.0.0",
        },
        "privacy": {
            "answerKeysExported": False,
            "learnerRecordsExported": False,
            "secretsExported": False,
            "note": (
                "Flag values, question-bank answers, learner records, and real "
                "infrastructure details are intentionally excluded. Policy-context "
                "rows record sensitivity flags so consumers can enforce access."
            ),
        },
        "counts": summary,
        "sourceFiles": [
            {"path": item, "sha256": sha256_file(ROOT / item)}
            for item in SOURCE_FILES
            if (ROOT / item).is_file()
        ],
    }
    classifications_doc = {
        "schema_version": SCHEMA_VERSION,
        "classifications": classifications,
        "customProperties": custom_properties,
    }
    glossary_doc = {
        "schema_version": SCHEMA_VERSION,
        "glossary": {
            "name": GLOSSARY_NAME,
            "description": "Competencies, frameworks, tracks, controls, and NICE components for SWOCTS Cyber Range.",
            "terms": sorted(
                glossary_terms,
                key=lambda item: (str(item.get("termType")), str(item.get("resourceId"))),
            ),
        },
    }
    curriculum_doc = {
        "schema_version": SCHEMA_VERSION,
        "tracks": curriculum_tracks,
        "workbooks": [
            workbooks_by_path[path] for path in sorted(workbooks_by_path)
        ],
        "frameworks": framework_defs,
        "learningCompetencies": frameworks_map.get("competencies") or [],
        "frameworkMap": {
            "version": frameworks_map.get("schema_version"),
            "lastReviewed": frameworks_map.get("last_reviewed"),
            "rule": clean_text(frameworks_map.get("rule")),
            "chapterDefaults": frameworks_map.get("chapter_defaults") or {},
            "labOverrides": frameworks_map.get("lab_overrides") or {},
        },
        "competencyTaxonomy": taxonomy,
        "achievements": sorted(achievements_list, key=lambda item: item["name"]),
        "badges": sorted(badges_list, key=lambda item: item["name"]),
        "curriculumManifest": {
            "lastReviewed": manifest.get("last_reviewed"),
            "notes": clean_text(manifest.get("notes")),
            "tracks": manifest.get("tracks") or [],
        },
    }
    labs_doc = {
        "schema_version": SCHEMA_VERSION,
        "count": len(labs),
        "labs": sorted(labs, key=lambda item: item["name"]),
    }
    tester_manifests = []
    for lab in sorted(labs, key=lambda item: item["name"]):
        tester = lab.get("tester") or {}
        if not tester.get("manifestPath"):
            continue
        tester_manifests.append(
            {
                "resourceId": f"manifest:{lab['name']}",
                "name": lab["name"],
                "labSlug": lab["name"],
                "sourcePath": tester["manifestPath"],
                "expectedServices": tester.get("expectedServices") or [],
                "healthTimeoutSeconds": tester.get("healthTimeoutSeconds"),
                "expectedFlagCount": tester.get("expectedFlagCount"),
                "expectedFlagIsPlaceholder": tester.get("expectedFlagIsPlaceholder"),
                "stepCount": tester.get("stepCount"),
                "stepNames": tester.get("stepNames") or [],
                "maxMemoryMb": tester.get("maxMemoryMb"),
                "maxCpu": tester.get("maxCpu"),
                "forbiddenNetworks": tester.get("forbiddenNetworks") or [],
            }
        )
    assessments_doc = {
        "schema_version": SCHEMA_VERSION,
        "contracts": {
            "version": contracts.get("version"),
            "basis": contracts.get("basis"),
            "prohibitedCollection": contracts.get("prohibited_collection") or [],
            "items": sorted(contract_items, key=lambda item: item["name"]),
        },
        "testerManifests": tester_manifests,
        "rubrics": sorted(rubrics, key=lambda item: item["name"]),
        "quizBanks": sorted(question_bank_summary, key=lambda item: str(item["id"])),
        "quizBankMetadata": {
            "version": question_banks.get("version"),
            "reviewedAt": question_banks.get("reviewed_at"),
            "status": question_banks.get("status"),
            "notes": question_banks.get("notes"),
        },
        "evidenceNotebook": {
            "version": opt_outs.get("version"),
            "title": opt_outs.get("title"),
            "reviewedAt": opt_outs.get("reviewed_at"),
            "policy": opt_outs.get("policy"),
            "optInCount": len(labs) - len(opt_outs_by_lab),
            "optOutCount": len(opt_outs_by_lab),
            "optOuts": [
                {"labSlug": slug, **dict(opt_outs_by_lab[slug])}
                for slug in sorted(opt_outs_by_lab)
            ],
        },
    }
    controls_doc = {
        "schema_version": SCHEMA_VERSION,
        "source": "platform/backend/app/data/opengrc-control-map.yaml",
        "status": controls_map.get("status"),
        "catalogueOwner": controls_map.get("catalogue_owner"),
        "proposedBy": controls_map.get("proposed_by"),
        "idNamespace": controls_map.get("id_namespace"),
        "controls": sorted(controls_list, key=lambda item: item["id"]),
    }
    data_dictionary_doc = {
        "schema_version": SCHEMA_VERSION,
        "source": "docs/DATA-DICTIONARY.md",
        "notes": "Derived classification/PII/secret indicators are heuristic aids; review against the source dictionary.",
        "fields": sorted(data_fields, key=lambda item: (item["section"], item["field"])),
        "tables": [
            {"name": name, "columns": data_tables[name]}
            for name in sorted(data_tables)
        ],
    }
    # Policy context file key order: stable sorted keys.
    policy_context = {key: policy_context[key] for key in sorted(policy_context)}
    relations_sorted = sorted(
        {
            (item.get("from"), item.get("to"), item.get("type")): item
            for item in relations
        }.values(),
        key=lambda item: (str(item.get("type")), str(item.get("from")), str(item.get("to"))),
    )
    relations_doc = {
        "schema_version": SCHEMA_VERSION,
        "relationCount": len(relations_sorted),
        "relations": relations_sorted,
    }
    summary_doc = {
        "schema_version": SCHEMA_VERSION,
        **summary,
        "byTrack": summary["byTrack"],
    }
    # Remove duplicate nested key ordering issues by making summary simple.
    summary_doc = {"schema_version": SCHEMA_VERSION, **summary}

    outputs = {
        "manifest.json": manifest_doc,
        "classifications.json": classifications_doc,
        "glossary.json": glossary_doc,
        "curriculum.json": curriculum_doc,
        "labs.json": labs_doc,
        "assessments.json": assessments_doc,
        "controls.json": controls_doc,
        "data-dictionary.json": data_dictionary_doc,
        "policy-context.json": policy_context,
        "relations.json": relations_doc,
        "summary.json": summary_doc,
    }
    outputs = {name: redact_flag_patterns(data) for name, data in outputs.items()}
    serialized = {name: canonical_json(data) for name, data in outputs.items()}

    # Final privacy guard: no real lab flag value or answer-key pattern may appear.
    forbidden_flags = []
    for lab_yaml, lab in raw_labs:
        value = str(lab.get("flag") or "").strip()
        if value.startswith("OCR{"):
            forbidden_flags.append(value)
    combined = "\n".join(serialized.values())
    leaked = sorted({value for value in forbidden_flags if value in combined})
    if leaked:
        raise SystemExit(f"refusing export: {len(leaked)} lab flag value(s) would be exported")
    if re.search(r"OCR\{[a-z0-9][a-z0-9_\-]{3,}\}", combined):
        raise SystemExit("refusing export: an OCR{...} answer-key pattern would be exported")

    # Add per-file hashes to manifest last (two-pass; manifest lists other files).
    file_meta = {}
    for name, content in serialized.items():
        if name == "manifest.json":
            continue
        file_meta[name] = {
            "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
            "bytes": len(content.encode("utf-8")),
            "records": len(outputs[name]) if isinstance(outputs[name], list) else None,
        }
    manifest_doc["files"] = file_meta
    serialized["manifest.json"] = canonical_json(manifest_doc)
    # Hard failure if replacing manifest changed anything unexpected.
    return serialized


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify generated files are current")
    parser.add_argument("--out", type=Path, default=OUT_DIR, help="output directory")
    args = parser.parse_args()

    out_dir: Path = args.out
    serialized = build_bundle()
    if args.check:
        problems = []
        for name, content in serialized.items():
            path = out_dir / name
            if not path.is_file():
                problems.append(f"missing: {relative(path) if path.is_relative_to(ROOT) else path}")
                continue
            if path.read_text(encoding="utf-8") != content:
                problems.append(f"stale: {relative(path) if path.is_relative_to(ROOT) else path}")
        if problems:
            print("OpenMetadata export check failed:", file=sys.stderr)
            for item in problems:
                print(f"  - {item}", file=sys.stderr)
            return 1
        print(f"OpenMetadata export is current ({len(serialized)} files)")
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)
    for name, content in serialized.items():
        with (out_dir / name).open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
    print(f"wrote {len(serialized)} OpenMetadata files to {out_dir}")
    for name in sorted(serialized):
        print(f"  {name}: {len(serialized[name].encode('utf-8'))} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
