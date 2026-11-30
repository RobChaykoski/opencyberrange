"""One question bank over every quiz source, with human review state.

Questions are authored in four places:

* the certification bank file (``certification-question-banks.yaml``);
* each lab's ``quiz.yaml``;
* a track's ``_track_quiz.yaml``;
* the level quiz tables.

Learners only ever see a sample. This service is the admin view: every prompt,
every option, the correct answer, the explanation, where it came from, and
whether a human has checked it. Review state is keyed by a stable question key
and stamped with the content hash at review time, so edited content falls back
to "changed since review" instead of inheriting an old approval.

The key format is ``<source>:<ref>:<question id>`` and must stay stable. It is
what the review table stores and what an admin sees when they open a question.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional

import yaml
from sqlalchemy.orm import Session, joinedload

from app.models import LevelQuiz, QuestionReview, User
from app.services import certification_quiz, exercise_quiz

REVIEW_STATUSES = ("unreviewed", "reviewed", "flagged")


def _content_hash(prompt: str, options: list[str], correct: int, explanation: str) -> str:
    payload = json.dumps(
        [prompt, options, correct, explanation], ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _question(
    *,
    source: str,
    source_ref: str,
    source_label: str,
    question_id: str,
    prompt: str,
    options: list[str],
    correct: int,
    explanation: str,
    reference: Optional[dict] = None,
    difficulty: str = "",
    domain: str = "",
    objective: str = "",
) -> dict:
    safe_correct = correct if isinstance(correct, int) and 0 <= correct < len(options) else 0
    return {
        "key": f"{source}:{source_ref}:{question_id}",
        "source": source,
        "source_ref": source_ref,
        "source_label": source_label,
        "question_id": question_id,
        "prompt": prompt,
        "options": options,
        "correct": safe_correct,
        "answer": options[safe_correct] if options else "",
        "explanation": explanation,
        "reference": reference or {"label": "", "url": ""},
        "difficulty": difficulty,
        "domain": domain,
        "objective": objective,
        "content_hash": _content_hash(prompt, options, safe_correct, explanation),
    }


def _certification_questions() -> list[dict]:
    rows = []
    for pathway in certification_quiz.pathways():
        label = " ".join(
            part for part in (pathway.get("name"), pathway.get("code")) if part
        )
        for question in pathway.get("questions") or []:
            reference = question.get("reference") or {}
            rows.append(
                _question(
                    source="certification",
                    source_ref=str(pathway.get("id") or ""),
                    source_label=label,
                    question_id=str(question.get("id") or ""),
                    prompt=str(question.get("prompt") or ""),
                    options=[str(option) for option in question.get("options") or []],
                    correct=question.get("correct"),
                    explanation=str(question.get("explanation") or ""),
                    reference={
                        "label": str(reference.get("label") or ""),
                        "url": str(reference.get("url") or ""),
                    },
                    difficulty=str(question.get("difficulty") or ""),
                    domain=str(question.get("domain") or ""),
                    objective=str(question.get("objective") or ""),
                )
            )
    return rows


def _file_bank_questions(
    path: Path, source: str, source_ref: str, source_label: str
) -> tuple[list[dict], Optional[str]]:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        quiz = exercise_quiz._normalize_quiz(raw, path, source)
    except (OSError, yaml.YAMLError, ValueError) as exc:
        return [], f"{source_ref}: {exc}"
    rows = []
    for question in quiz["questions"]:
        reference = question.get("reference") or {}
        rows.append(
            _question(
                source=source,
                source_ref=source_ref,
                source_label=source_label,
                question_id=str(question.get("id") or ""),
                prompt=question.get("prompt") or "",
                options=question.get("options") or [],
                correct=question.get("correct"),
                explanation=question.get("explanation") or "",
                reference={
                    "label": str(reference.get("label") or ""),
                    "url": str(reference.get("url") or ""),
                },
                difficulty=str(question.get("difficulty") or ""),
            )
        )
    return rows, None


def _lab_and_track_questions() -> tuple[list[dict], list[str]]:
    rows: list[dict] = []
    errors: list[str] = []
    root = exercise_quiz.LABS_ROOT
    if not root.exists():
        # Host-side tools and tests run from the repository, where the labs
        # live under platform/labs rather than the container's /labs mount.
        root = Path(__file__).resolve().parents[3] / "labs"
    if not root.exists():
        return rows, errors
    tracks: dict[Path, str] = {}
    for lab_yaml in sorted(root.rglob("lab.yaml")):
        lab_dir = lab_yaml.parent
        track_dir = lab_dir.parent
        tracks.setdefault(track_dir, track_dir.name)
        lab_quiz = lab_dir / "quiz.yaml"
        if not lab_quiz.is_file():
            lab_quiz = lab_dir / "quiz.yml"
        if not lab_quiz.is_file():
            lab_quiz = lab_dir / "quiz.json"
        if lab_quiz.is_file():
            found, error = _file_bank_questions(
                lab_quiz, "lab", lab_dir.name, lab_dir.name.replace("-", " ")
            )
            rows.extend(found)
            if error:
                errors.append(error)
    for track_dir in sorted(tracks):
        for name in ("_track_quiz.yaml", "_track_quiz.yml", "_track_quiz.json"):
            candidate = track_dir / name
            if candidate.is_file():
                found, error = _file_bank_questions(
                    candidate, "track", track_dir.name, f"{track_dir.name} track"
                )
                rows.extend(found)
                if error:
                    errors.append(error)
                break
    return rows, errors


def _level_questions(db: Session) -> list[dict]:
    rows = []
    quizzes = (
        db.query(LevelQuiz)
        .options(joinedload(LevelQuiz.questions), joinedload(LevelQuiz.level))
        .all()
    )
    for quiz in quizzes:
        level = quiz.level
        track_name = level.track.name if level and level.track else ""
        label = " / ".join(
            part
            for part in (track_name, level.name if level else "", quiz.title)
            if part
        )
        for question in quiz.questions:
            try:
                options = json.loads(question.options or "[]")
            except (TypeError, ValueError):
                options = []
            rows.append(
                _question(
                    source="level",
                    source_ref=str(quiz.level_id),
                    source_label=label,
                    question_id=str(question.id),
                    prompt=question.question or "",
                    options=[str(option) for option in options],
                    correct=question.correct_index,
                    explanation=question.explanation or "",
                )
            )
    return rows


def collect(db: Session) -> list[dict]:
    """Every question from every source, without review state."""
    return collect_with_errors(db)[0]


def collect_with_errors(db: Session) -> tuple[list[dict], list[str]]:
    """Every question, plus the banks that could not be loaded.

    A new or edited bank that fails validation is reported instead of silently
    disappearing from the review view.
    """
    rows = _certification_questions()
    lab_rows, errors = _lab_and_track_questions()
    rows.extend(lab_rows)
    rows.extend(_level_questions(db))
    return rows, errors


def _reviews(db: Session, institution_id: str) -> dict[str, QuestionReview]:
    rows = (
        db.query(QuestionReview)
        .filter(QuestionReview.institution_id == institution_id)
        .all()
    )
    return {row.question_key: row for row in rows}


def _review_payload(row: Optional[QuestionReview], current_hash: str) -> dict:
    if row is None:
        return {
            "status": "unreviewed",
            "stored_status": "unreviewed",
            "note": "",
            "reviewed_by": None,
            "reviewed_at": None,
            "changed_since_review": False,
        }
    changed = row.content_hash != current_hash
    status = "unreviewed" if changed and row.status == "reviewed" else row.status
    return {
        "status": status,
        "stored_status": row.status,
        "note": row.note or "",
        "reviewed_by": row.reviewer.username if row.reviewer else None,
        "reviewed_at": row.reviewed_at.isoformat() if row.reviewed_at else None,
        "changed_since_review": changed and row.status != "unreviewed",
    }


def all_questions(
    db: Session,
    institution_id: str,
    *,
    source: str = "",
    status: str = "",
    search: str = "",
) -> dict:
    """Return every question with review state, filtered for the workspace."""
    questions, errors = collect_with_errors(db)
    reviews = _reviews(db, institution_id)
    for question in questions:
        question["review"] = _review_payload(
            reviews.get(question["key"]), question["content_hash"]
        )

    by_source: dict[str, int] = {}
    by_status: dict[str, int] = {}
    for question in questions:
        by_source[question["source"]] = by_source.get(question["source"], 0) + 1
        state = question["review"]["status"]
        by_status[state] = by_status.get(state, 0) + 1

    filtered = questions
    if source:
        filtered = [row for row in filtered if row["source"] == source]
    if status:
        filtered = [row for row in filtered if row["review"]["status"] == status]
    needle = search.strip().lower()
    if needle:
        filtered = [
            row
            for row in filtered
            if needle in row["prompt"].lower()
            or needle in row["key"].lower()
            or needle in row["source_label"].lower()
            or any(needle in option.lower() for option in row["options"])
        ]

    correct_first = sum(
        1 for row in questions if row["options"] and row["correct"] == 0
    )
    return {
        "summary": {
            "total": len(questions),
            "by_source": by_source,
            "by_status": by_status,
            "correct_first": correct_first,
            "reviewed": by_status.get("reviewed", 0),
            "flagged": by_status.get("flagged", 0),
            "unreviewed": by_status.get("unreviewed", 0),
        },
        "filtered": len(filtered),
        "filters": {"source": source, "status": status, "search": search},
        "errors": errors,
        "questions": filtered,
    }


def record_review(
    db: Session,
    user: User,
    key: str,
    status: str,
    note: str = "",
    expected_hash: Optional[str] = None,
) -> dict:
    """Store a human review for one question, against its current content."""
    if status not in REVIEW_STATUSES:
        raise ValueError(f"status must be one of {', '.join(REVIEW_STATUSES)}")
    question = next((row for row in collect(db) if row["key"] == key), None)
    if question is None:
        raise KeyError(key)
    if expected_hash and expected_hash != question["content_hash"]:
        raise ValueError(
            "This question changed since it was loaded. Refresh and review it again."
        )

    institution_id = getattr(user, "institution_id", None) or "default"
    row = (
        db.query(QuestionReview)
        .filter(
            QuestionReview.institution_id == institution_id,
            QuestionReview.question_key == key,
        )
        .first()
    )
    if row is None:
        row = QuestionReview(
            institution_id=institution_id,
            question_key=key,
            source=question["source"],
            source_ref=question["source_ref"],
            content_hash=question["content_hash"],
        )
        db.add(row)

    row.content_hash = question["content_hash"]
    row.status = status
    row.note = (note or "").strip() or None
    if status == "unreviewed":
        row.reviewed_by = None
        row.reviewed_at = None
    else:
        row.reviewed_by = user.id
        row.reviewed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    db.refresh(row)
    question["review"] = _review_payload(row, question["content_hash"])
    return question


def counts_by_source(questions: Iterable[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for question in questions:
        counts[question["source"]] = counts.get(question["source"], 0) + 1
    return counts
