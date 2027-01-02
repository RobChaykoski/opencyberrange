"""Lab discovery schema helper avoids no-op ALTER TABLE statements."""

from __future__ import annotations

from app.services import lab_columns


class _Inspector:
    def __init__(self, names):
        self.names = names

    def get_columns(self, table):
        assert table == "labs"
        return [{"name": name} for name in self.names]


class _FakeDB:
    def __init__(self):
        self.executed = []
        self.commits = 0
        self.rollbacks = 0

    def get_bind(self):
        return object()

    def execute(self, statement):
        self.executed.append(str(statement))

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


def test_existing_columns_are_not_altered_again(monkeypatch):
    names = [col for col, _ in lab_columns.OPTIONAL_LAB_COLUMNS]
    monkeypatch.setattr(lab_columns, "sa_inspect", lambda bind: _Inspector(names))
    db = _FakeDB()
    added = lab_columns.ensure_lab_validation_columns(db)
    assert added == []
    assert db.executed == []
    assert db.commits == 0
    assert db.rollbacks == 0


def test_missing_optional_columns_are_added_once(monkeypatch):
    monkeypatch.setattr(lab_columns, "sa_inspect", lambda bind: _Inspector(["id", "name"]))
    db = _FakeDB()
    added = lab_columns.ensure_lab_validation_columns(db)
    assert added == [col for col, _ in lab_columns.OPTIONAL_LAB_COLUMNS]
    assert len(db.executed) == len(lab_columns.OPTIONAL_LAB_COLUMNS)
    assert db.commits == len(lab_columns.OPTIONAL_LAB_COLUMNS)
    assert db.rollbacks == 0
