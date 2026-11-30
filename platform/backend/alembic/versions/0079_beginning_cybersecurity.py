"""Rename the high-school pathway to Beginning Cybersecurity.

The lab files and workbook chapters moved in the same release. This migration
keeps the existing rows (and therefore completion history) aligned with the new
slugs, removes the grade numbers from the level positions, and rewrites the
workbook paths.

Revision ID: 0079_beginning_cybersecurity
Revises: 0078_journey_tickets
"""

from __future__ import annotations

import re

import sqlalchemy as sa
from alembic import op

revision = "0079_beginning_cybersecurity"
down_revision = "0078_journey_tickets"
branch_labels = None
depends_on = None

OLD_TRACK = "high-school"
NEW_TRACK = "beginning-cybersecurity"
LEVEL_MAP = {9: 1, 10: 2, 11: 3, 12: 4}
CHAPTER_MAP = {
    "CH_HS09_Grade_9_RangeBox_Basics": "CH_BC01_RangeBox_Foundations",
    "CH_HS10_Grade_10_RangeBox_Basics": "CH_BC02_Command_Line_Files_Networks",
    "CH_HS11_Grade_11_Defensive_Security": "CH_BC03_Defensive_Evidence",
    "CH_HS12_Grade_12_Applied_Cybersecurity": "CH_BC04_Applied_Challenges",
}


def _lab_slug_map(conn) -> dict[str, str]:
    rows = conn.execute(
        sa.text("select slug from labs where slug like :prefix"),
        {"prefix": f"{OLD_TRACK}-%"},
    ).scalars()
    mapping: dict[str, str] = {}
    for slug in rows:
        match = re.match(rf"{OLD_TRACK}-(\d+)-(\d+)-(.*)", slug)
        if not match:
            continue
        level, number, rest = match.groups()
        target = LEVEL_MAP.get(int(level))
        if target is None:
            continue
        mapping[slug] = f"{NEW_TRACK}-{target}-{number}-{rest}"
    return mapping


def _reverse_slug_map(conn) -> dict[str, str]:
    rows = conn.execute(
        sa.text("select slug from labs where slug like :prefix"),
        {"prefix": f"{NEW_TRACK}-%"},
    ).scalars()
    mapping: dict[str, str] = {}
    for slug in rows:
        match = re.match(rf"{NEW_TRACK}-(\d+)-(\d+)-(.*)", slug)
        if not match:
            continue
        level, number, rest = match.groups()
        target = {value: key for key, value in LEVEL_MAP.items()}.get(int(level))
        if target is None:
            continue
        mapping[slug] = f"{OLD_TRACK}-{target}-{number}-{rest}"
    return mapping


def _rename_track(conn) -> None:
    old = conn.execute(
        sa.text("select id from tracks where slug = :slug"), {"slug": OLD_TRACK}
    ).scalar()
    new = conn.execute(
        sa.text("select id from tracks where slug = :slug"), {"slug": NEW_TRACK}
    ).scalar()
    if old is None:
        if new is not None:
            conn.execute(
                sa.text("update tracks set name = :name where id = :id"),
                {"name": "Beginning Cybersecurity", "id": new},
            )
        return
    if new is None:
        conn.execute(
            sa.text("update tracks set slug = :slug, name = :name where id = :id"),
            {"slug": NEW_TRACK, "name": "Beginning Cybersecurity", "id": old},
        )
        new = old
    else:
        # A target track already exists: move levels over and drop the old row.
        conn.execute(
            sa.text("update levels set track_id = :new where track_id = :old"),
            {"new": new, "old": old},
        )
        conn.execute(sa.text("delete from tracks where id = :id"), {"id": old})

    for old_level, new_level in LEVEL_MAP.items():
        old_id = conn.execute(
            sa.text(
                "select id from levels where track_id = :track and level_number = :number"
            ),
            {"track": new, "number": old_level},
        ).scalar()
        if old_id is None:
            continue
        target_id = conn.execute(
            sa.text(
                "select id from levels where track_id = :track and level_number = :number"
            ),
            {"track": new, "number": new_level},
        ).scalar()
        if target_id is not None:
            conn.execute(
                sa.text("update labs set level_id = :target where level_id = :old"),
                {"target": target_id, "old": old_id},
            )
            conn.execute(sa.text("delete from levels where id = :id"), {"id": old_id})
        else:
            conn.execute(
                sa.text("update levels set level_number = :number where id = :id"),
                {"number": new_level, "id": old_id},
            )


def upgrade() -> None:
    conn = op.get_bind()
    _rename_track(conn)

    for old_slug, new_slug in _lab_slug_map(conn).items():
        conn.execute(
            sa.text("update labs set slug = :new where slug = :old"),
            {"new": new_slug, "old": old_slug},
        )

    for old_dir, new_dir in CHAPTER_MAP.items():
        conn.execute(
            sa.text(
                "update labs set workbook = replace(workbook, :old, :new) "
                "where workbook like :pattern"
            ),
            {
                "old": f"wiki/range/{OLD_TRACK}/{old_dir}/",
                "new": f"wiki/range/{NEW_TRACK}/{new_dir}/",
                "pattern": f"wiki/range/{OLD_TRACK}/{old_dir}/%",
            },
        )


def downgrade() -> None:
    conn = op.get_bind()

    for old_dir, new_dir in CHAPTER_MAP.items():
        conn.execute(
            sa.text(
                "update labs set workbook = replace(workbook, :new, :old) "
                "where workbook like :pattern"
            ),
            {
                "old": f"wiki/range/{OLD_TRACK}/{old_dir}/",
                "new": f"wiki/range/{NEW_TRACK}/{new_dir}/",
                "pattern": f"wiki/range/{NEW_TRACK}/{new_dir}/%",
            },
        )

    reverse_levels = {value: key for key, value in LEVEL_MAP.items()}
    for new_slug, old_slug in _reverse_slug_map(conn).items():
        conn.execute(
            sa.text("update labs set slug = :old where slug = :new"),
            {"old": old_slug, "new": new_slug},
        )

    track = conn.execute(
        sa.text("select id from tracks where slug = :slug"), {"slug": NEW_TRACK}
    ).scalar()
    if track is not None:
        for new_level, old_level in reverse_levels.items():
            conn.execute(
                sa.text(
                    "update levels set level_number = :old "
                    "where track_id = :track and level_number = :new"
                ),
                {"old": old_level, "new": new_level, "track": track},
            )
        conn.execute(
            sa.text("update tracks set slug = :slug, name = :name where id = :id"),
            {"slug": OLD_TRACK, "name": "Beginner Cybersecurity", "id": track},
        )
