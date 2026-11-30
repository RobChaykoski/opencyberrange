"""Set age-neutral names for the Beginning Cybersecurity levels.

Revision ID: 0080_beginning_level_names
Revises: 0079_beginning_cybersecurity
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0080_beginning_level_names"
down_revision = "0079_beginning_cybersecurity"
branch_labels = None
depends_on = None

NAMES = {
    1: ("RangeBox Foundations", "Launching the practice desktop, terminal basics, and file discovery"),
    2: ("Command Line, Files, and Networks", "Terminal fluency, permissions, processes, HTTP, service observation, logs, and evidence"),
    3: ("Defensive Evidence", "Reading logs, spotting suspicious requests, and explaining evidence"),
    4: ("Applied Challenges", "Community event challenges, metadata, and browser-only investigations"),
}
OLD_NAMES = {
    1: "Beginner Stage 1 · RangeBox Foundations",
    2: "Beginner Stage 2 · Command Line, Files, and Networks",
    3: "Beginner Stage 3 · Defensive Evidence",
    4: "Beginner Stage 4 · Applied Challenges",
}


def _track_id(conn) -> int | None:
    return conn.execute(
        sa.text("select id from tracks where slug = 'beginning-cybersecurity'")
    ).scalar()


def upgrade() -> None:
    conn = op.get_bind()
    track = _track_id(conn)
    if track is None:
        return
    for number, (name, description) in NAMES.items():
        conn.execute(
            sa.text(
                "update levels set name = :name, description = :description "
                "where track_id = :track and level_number = :number"
            ),
            {
                "name": name,
                "description": description,
                "track": track,
                "number": number,
            },
        )


def downgrade() -> None:
    conn = op.get_bind()
    track = _track_id(conn)
    if track is None:
        return
    for number, name in OLD_NAMES.items():
        conn.execute(
            sa.text(
                "update levels set name = :name "
                "where track_id = :track and level_number = :number"
            ),
            {"name": name, "track": track, "number": number},
        )
