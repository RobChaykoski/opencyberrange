"""The beginning pathway must build skills and difficulty in order."""

from __future__ import annotations

from pathlib import Path

import yaml

LABS = Path(__file__).resolve().parents[2] / "labs" / "Beginning Cybersecurity"
PREFIX = "beginning-cybersecurity"
DIFFICULTY_RANK = {"beginner": 0, "intermediate": 1, "advanced": 2, "expert": 3}


def _labs():
    rows = {}
    for path in LABS.iterdir():
        if not path.is_dir() or path.name.startswith("_"):
            continue
        data = yaml.safe_load((path / "lab.yaml").read_text(encoding="utf-8")) or {}
        rows[path.name] = data
    return rows


def test_pathway_slugs_and_levels_are_beginner_numbered():
    rows = _labs()
    assert len(rows) == 18
    levels = set()
    for slug in rows:
        assert slug.startswith(f"{PREFIX}-"), slug
        level = int(slug.split("-")[2])
        assert 1 <= level <= 4, slug
        levels.add(level)
    assert levels == {1, 2, 3, 4}


def test_every_exercise_builds_on_an_earlier_exercise():
    rows = _labs()
    for slug, data in rows.items():
        level = int(slug.split("-")[2])
        prereqs = data.get("prerequisites") or []
        if level == 1 and slug.endswith("1-1-rangebox-first-steps"):
            assert prereqs == []
            continue
        assert prereqs, f"{slug} has no prerequisite"
        for prereq in prereqs:
            assert prereq in rows, f"{slug} references missing prerequisite {prereq}"
            prereq_level = int(prereq.split("-")[2])
            assert prereq_level <= level, f"{slug} depends on a later level"
        if level > 1:
            number = int(slug.split("-")[3])
            if number == 1:
                assert any(
                    int(prereq.split("-")[2]) == level - 1 for prereq in prereqs
                ), f"{slug} does not build on the previous level"


def test_difficulty_does_not_decrease_between_levels():
    rows = _labs()
    level_rank: dict[int, int] = {}
    for slug, data in rows.items():
        level = int(slug.split("-")[2])
        rank = DIFFICULTY_RANK.get(str(data.get("difficulty")), -1)
        assert rank >= 0, f"{slug} has an unknown difficulty"
        level_rank[level] = max(level_rank.get(level, 0), rank)
    ordered = [level_rank[level] for level in sorted(level_rank)]
    assert ordered == sorted(ordered), ordered
    assert ordered[-1] >= DIFFICULTY_RANK["intermediate"]
