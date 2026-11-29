"""Preloaded survey templates for onboarding and experience feedback."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "survey-templates.yaml"

QUESTION_TYPES = {"scale", "choice", "text"}


@lru_cache(maxsize=1)
def templates() -> list[dict]:
    payload = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8")) or {}
    rows = payload.get("templates") or []
    return [row for row in rows if isinstance(row, dict) and row.get("id")]


def template(template_id: str) -> dict | None:
    return next(
        (row for row in templates() if str(row.get("id")) == str(template_id)),
        None,
    )


def validate() -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for row in templates():
        template_id = str(row.get("id") or "")
        if not template_id:
            errors.append("template without an id")
            continue
        if template_id in seen:
            errors.append(f"duplicate template id: {template_id}")
        seen.add(template_id)
        if not row.get("title"):
            errors.append(f"{template_id}: title is required")
        questions = row.get("questions") or []
        if not questions:
            errors.append(f"{template_id}: at least one question is required")
        for index, question in enumerate(questions, 1):
            if not isinstance(question, dict):
                errors.append(f"{template_id} q{index}: not an object")
                continue
            if not str(question.get("prompt") or "").strip():
                errors.append(f"{template_id} q{index}: prompt is required")
            kind = str(question.get("type") or "")
            if kind not in QUESTION_TYPES:
                errors.append(f"{template_id} q{index}: unknown type {kind!r}")
            if kind == "choice" and len(question.get("options") or []) < 2:
                errors.append(f"{template_id} q{index}: choice needs two options")
    return errors


def payload(row: dict) -> dict:
    return {
        "id": str(row.get("id")),
        "title": row.get("title"),
        "audience": row.get("audience", "learner"),
        "description": row.get("description", ""),
        "questions": [
            {
                "prompt": question.get("prompt"),
                "type": question.get("type"),
                "options": question.get("options") or [],
                "required": bool(question.get("required", False)),
            }
            for question in row.get("questions") or []
            if isinstance(question, dict)
        ],
    }
