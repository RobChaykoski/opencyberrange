"""Compatibility columns for lab discovery.

Some installs run the application as a role that does not own the schema
(``ocr_migrator`` owns the tables but the runtime role is ``ocr_app``). A
plain ``ALTER TABLE ... ADD COLUMN`` therefore fails with "must be owner of
table labs" even when the column already exists. Check the live schema first
and only attempt DDL for genuinely missing columns.
"""

from __future__ import annotations

from sqlalchemy import inspect as sa_inspect
from sqlalchemy import text

OPTIONAL_LAB_COLUMNS = (
    ("validation_status", "VARCHAR(20)"),
    ("validation_errors", "TEXT"),
    ("validated_at", "TIMESTAMP"),
    ("requires_kvm", "BOOLEAN DEFAULT FALSE"),
    ("counts_toward_certificate", "BOOLEAN DEFAULT TRUE NOT NULL"),
)


def ensure_lab_validation_columns(db) -> list[str]:
    """Add missing optional lab columns. Returns the columns added.

    Existing columns are never altered, so a runtime role that is not the
    table owner produces no database errors on a healthy schema.
    """
    try:
        existing = {
            str(column["name"])
            for column in sa_inspect(db.get_bind()).get_columns("labs")
        }
    except Exception:
        existing = set()

    added: list[str] = []
    for col, coltype in OPTIONAL_LAB_COLUMNS:
        if col in existing:
            continue
        try:
            db.execute(
                text(f"ALTER TABLE labs ADD COLUMN {col} {coltype}")  # sql-safe: DDL; col/coltype from the constant allowlist above
            )
            db.commit()
            added.append(col)
        except Exception as exc:  # pragma: no cover - depends on DB role/grant
            db.rollback()
            print(
                f"Skipping labs.{col}: {exc}. "
                "Run migrations as the schema owner to add it."
            )
    return added
