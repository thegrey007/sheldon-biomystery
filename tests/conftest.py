"""Shared fixtures. Every test here runs offline: no model call, no network,
and no data beyond what a test builds for itself."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from _orca import ORCA_ANSWER, ORCA_ROW, TEMPLATE


@pytest.fixture
def orca_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A data root holding a one-task `published` split, its answers, a
    template, a source folder, a stand-in verifier's rubric folder."""
    root = tmp_path / "data"
    d = root / "orca-bench"
    (d / "src").mkdir(parents=True)
    (d / "rubrics").mkdir()
    (d / "published.jsonl").write_text(json.dumps(ORCA_ROW) + "\n")
    (d / "answers.published.json").write_text(json.dumps({ORCA_ROW["id"]: ORCA_ANSWER}))
    (d / "template.md").write_text(TEMPLATE)
    for event in ORCA_ANSWER["events"]:
        (d / "rubrics" / f"{event['event_id']}.json").write_text("{}")
    monkeypatch.setenv("SHELDON_DATA", str(root))
    monkeypatch.setenv("SHELDON_RUNS", str(tmp_path / "runs"))
    return root


@pytest.fixture
def orca_opts() -> dict:
    return {
        "interface": "upstream",
        "instruction_template": "orca-bench/template.md",
        "source_dir": "orca-bench/src",
        "answers": "orca-bench/answers.published.json",
    }
