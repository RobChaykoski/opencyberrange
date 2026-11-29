"""Prebuilt consent statements with strict autofill variables.

A statement is rendered only when every variable it names has a value (or a
declared default). Rendering fails on a missing value instead of shipping a
sentence with an unfilled promise in it. Formal research consent is a separate
statement so a course survey can never imply ethics approval.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

DATA_FILE = (
    Path(__file__).resolve().parent.parent / "data" / "consent-statements.yaml"
)
VARIABLE = re.compile(r"\{([a-z][a-z0-9_]*)\}")


@lru_cache(maxsize=1)
def statements() -> list[dict]:
    payload = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8")) or {}
    return [
        row
        for row in payload.get("statements") or []
        if isinstance(row, dict) and row.get("id")
    ]


def statement(statement_id: str) -> dict | None:
    return next(
        (row for row in statements() if str(row.get("id")) == str(statement_id)),
        None,
    )


def _declared(row: dict) -> set[str]:
    return set((row.get("variables") or {}).keys())


def _used(row: dict) -> set[str]:
    text = " ".join(
        str(row.get(key) or "") for key in ("body", "acknowledgement")
    )
    return set(VARIABLE.findall(text))


def validate() -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for row in statements():
        statement_id = str(row.get("id"))
        if statement_id in seen:
            errors.append(f"duplicate statement id: {statement_id}")
        seen.add(statement_id)
        if not row.get("title"):
            errors.append(f"{statement_id}: title is required")
        if not str(row.get("body") or "").strip():
            errors.append(f"{statement_id}: body is required")
        missing = _used(row) - _declared(row)
        if missing:
            errors.append(
                f"{statement_id}: undeclared variable(s): {', '.join(sorted(missing))}"
            )
    return errors


def render(statement_id: str, values: dict[str, str] | None = None) -> dict:
    """Return the statement with variables filled, or raise ValueError."""
    row = statement(statement_id)
    if row is None:
        raise ValueError(f"unknown consent statement: {statement_id}")
    values = values or {}
    declared = row.get("variables") or {}
    resolved: dict[str, str] = {}
    for name, spec in declared.items():
        supplied = str(values.get(name) or "").strip()
        fallback = str((spec or {}).get("default") or "").strip()
        if not supplied and not fallback:
            raise ValueError(f"missing value for {name}")
        resolved[name] = supplied or fallback

    def fill(text: str) -> str:
        def replace(match: re.Match[str]) -> str:
            name = match.group(1)
            if name not in resolved:
                raise ValueError(f"missing value for {name}")
            return resolved[name]

        return VARIABLE.sub(replace, text)

    return {
        "id": statement_id,
        "title": row.get("title"),
        "purpose": row.get("purpose"),
        "audience": row.get("audience", "learner"),
        "body": fill(str(row.get("body") or "")).strip(),
        "acknowledgement": fill(str(row.get("acknowledgement") or "")).strip(),
        "requires_acknowledgement": bool(row.get("requires_acknowledgement", True)),
        "variables": [
            {
                "name": name,
                "label": (spec or {}).get("label", name),
                "default": (spec or {}).get("default", ""),
                "example": (spec or {}).get("example", ""),
            }
            for name, spec in declared.items()
        ],
    }


def payload(row: dict) -> dict:
    return {
        "id": str(row.get("id")),
        "title": row.get("title"),
        "purpose": row.get("purpose"),
        "audience": row.get("audience", "learner"),
        "body": str(row.get("body") or "").strip(),
        "acknowledgement": str(row.get("acknowledgement") or "").strip(),
        "requires_acknowledgement": bool(row.get("requires_acknowledgement", True)),
        "variables": [
            {
                "name": name,
                "label": (spec or {}).get("label", name),
                "default": (spec or {}).get("default", ""),
                "example": (spec or {}).get("example", ""),
            }
            for name, spec in (row.get("variables") or {}).items()
        ],
    }
