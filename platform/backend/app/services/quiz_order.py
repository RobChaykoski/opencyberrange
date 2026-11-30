"""Deterministic option order for quizzes.

Question banks are authored with the correct option first, so serving them in
file order makes every question a pattern match on A. This module derives a
stable permutation from the attempt (or the learner and quiz) and the question
id. The same inputs always produce the same order, so grading maps a displayed
index back to the authored index without storing anything extra, while the
order still differs between learners and between attempts.

The seed must not depend on process state: ``hash()`` is salted per process and
would change between the GET and the POST on different workers.
"""

from __future__ import annotations

import hashlib
import random


def _rng(*parts: object) -> random.Random:
    material = "\x1f".join(str(part) for part in parts).encode("utf-8")
    seed = int.from_bytes(hashlib.sha256(material).digest()[:8], "big")
    return random.Random(seed)


def order(*parts: object, count: int) -> list[int]:
    """Return the displayed position -> authored index mapping."""
    indices = list(range(count))
    _rng(*parts).shuffle(indices)
    return indices


def shuffled(options: list[str], *parts: object) -> tuple[list[str], list[int]]:
    indices = order(*parts, count=len(options))
    return [options[index] for index in indices], indices


def authored_index(display_index: int | None, indices: list[int]) -> int | None:
    if display_index is None or not 0 <= display_index < len(indices):
        return None
    return indices[display_index]


def displayed_index(authored: int, indices: list[int]) -> int | None:
    try:
        return indices.index(authored)
    except ValueError:
        return None
