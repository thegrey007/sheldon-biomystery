"""Appends to run files repeat after a short OSError, and a trace survives a write that keeps failing."""

from __future__ import annotations

import builtins

from sheldon.core import io
from sheldon.core.trace import Trace


def test_append_line_repeats_after_an_oserror(monkeypatch, tmp_path):
    real_open = builtins.open
    failures = {"left": 2}

    def flaky_open(path, *args, **kw):
        if str(path).endswith("x.jsonl") and failures["left"]:
            failures["left"] -= 1
            raise OSError(5, "Input/output error")
        return real_open(path, *args, **kw)

    monkeypatch.setattr(io, "APPEND_RETRY_SECONDS", (0.0, 0.0, 0.0))
    monkeypatch.setattr(builtins, "open", flaky_open)
    io.append_line(tmp_path / "x.jsonl", "one")
    monkeypatch.setattr(builtins, "open", real_open)
    assert (tmp_path / "x.jsonl").read_text(encoding="utf-8") == "one\n"


def test_trace_keeps_the_event_when_the_file_write_fails(monkeypatch, tmp_path):
    def broken(path, line):
        raise OSError(5, "Input/output error")

    monkeypatch.setattr("sheldon.core.trace.append_line", broken)
    trace = Trace("t", path=tmp_path / "t.jsonl")
    trace.log("step", n=1)
    assert trace.events[-1]["kind"] == "step"


def test_workspaces_go_under_the_workspace_root_when_it_is_set(tmp_path, monkeypatch):
    from sheldon.core.io import workspaces_root

    run_dir = tmp_path / "runs" / "bench__direct__full__exp1__abc"
    monkeypatch.delenv("SHELDON_WORKSPACES", raising=False)
    assert workspaces_root(run_dir) == run_dir / "workspace"
    monkeypatch.setenv("SHELDON_WORKSPACES", str(tmp_path / "volume"))
    assert workspaces_root(run_dir) == tmp_path / "volume" / "bench__direct__full__exp1__abc"
