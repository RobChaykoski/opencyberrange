"""The deploy-time tool sync fills labs.tools from the central requirements."""

from __future__ import annotations

import json
import uuid

import pytest

from app.models import Lab
from app.scripts import sync_lab_tools


@pytest.mark.db
def test_sync_fills_missing_tool_metadata(db_session, monkeypatch, tmp_path):
    # No lab.yaml in the patched root: the central file is the only source.
    monkeypatch.setattr(sync_lab_tools, "LABS_DIR", tmp_path)
    suffix = uuid.uuid4().hex[:8]
    lab = Lab(
        name=f"Tool sync {suffix}",
        slug="linux-1-1-ssh-service-detection",
        description="tool sync test",
        compose_file="services: {}\n",
        is_active=True,
        visibility="public",
        tools=None,
    )
    db_session.add(lab)
    db_session.commit()
    db_session.refresh(lab)
    try:
        updated = sync_lab_tools.sync(db_session)
        db_session.refresh(lab)
        assert updated >= 1
        tools = json.loads(lab.tools or "[]")
        assert "nmap" in tools
        assert "terminal" in tools
    finally:
        db_session.query(Lab).filter(Lab.id == lab.id).delete()
        db_session.commit()
