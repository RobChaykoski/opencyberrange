from pathlib import Path

import pytest
import yaml

from app.scripts.seed_curriculum import EXTRA_LEVELS, TRACKS
from app.services.lab_naming import parse_lab_slug

LABS_DIR = Path(__file__).resolve().parents[2] / "labs"


@pytest.mark.parametrize(
    "dirname,expected",
    [
        ("windows-1-1-basic-port-scan", ("windows", 1, 1)),
        (
            "beginning-cybersecurity-2-1-rangebox-network-basics",
            ("beginning-cybersecurity", 2, 1),
        ),
        (
            "software-security-2-1-diagnostics-command-injection",
            ("software-security", 2, 1),
        ),
        (
            "forensics-1-1-windows-memory-volatility",
            ("forensics", 1, 1),
        ),
        (
            "linux-midterm-3-blind-penetration-test",
            ("linux", 9, 103),
        ),
        ("windows-D1-2-drill", ("windows", 901, 2)),
        ("not-a-lab", (None, None, None)),
    ],
)
def test_parse_lab_slug(dirname, expected):
    assert parse_lab_slug(dirname) == expected


def test_every_lab_directory_matches_a_seeded_track_and_level():
    seeded_tracks = {
        track["slug"]: {level["level_number"] for level in track.get("levels", [])}
        for track in TRACKS
    }
    for extra in EXTRA_LEVELS:
        seeded_tracks.setdefault(extra["track_slug"], set()).add(extra["level_number"])

    checked = 0
    for path in sorted(LABS_DIR.rglob("lab.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        dirname = path.parent.name
        if not data or dirname.startswith("_"):
            continue
        track_slug, level_num, _ = parse_lab_slug(dirname)
        assert track_slug in seeded_tracks, (
            f"{dirname}: track {track_slug!r} is not in seed_curriculum.TRACKS; "
            "admin lab discovery skips it"
        )
        if level_num is not None:
            lookup_level = level_num - 900 if level_num >= 900 else level_num
            assert lookup_level in seeded_tracks[track_slug], (
                f"{dirname}: level {lookup_level} is not seeded for track {track_slug!r}"
            )
        checked += 1
    assert checked >= 220
