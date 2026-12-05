"""Blind test runners kept from the retrievals directory (`blind_test_runs_see_retrievals: false`)."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any

from sheldon.core.probes import CallableProbe, ProbeResult, ProbeSet, RecallProbe, ShellProbe
from sheldon.methods.sheldon import atomic_tests


class _RecordingSandbox:
    """Stands in for the bubblewrap sandbox: keeps what `wrap` was asked to mount, runs nothing."""

    network = True

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def wrap(self, argv, **kwargs):
        self.calls.append(kwargs)
        raise RuntimeError("not run")


def _shell(tmp_path, sandbox=None):
    shell = ShellProbe(cwd=tmp_path / "ws", record_dir=tmp_path / "retrievals" / "t", sandbox=sandbox)
    shell.env["SHELDON_WORKSPACE"] = str(tmp_path / "ws")
    return shell


def test_shell_copy_has_no_retrievals_and_leaves_the_shared_shell_alone(tmp_path):
    shell = _shell(tmp_path)
    sealed = shell.without_retrievals()
    assert sealed.record_dir is None and "SHELDON_RETRIEVALS" not in sealed.env
    assert sealed.env["SHELDON_WORKSPACE"] == str(tmp_path / "ws") and sealed.cwd == shell.cwd
    assert "retriev" not in sealed.description.lower()
    assert shell.record_dir == str(tmp_path / "retrievals" / "t")
    assert shell.env["SHELDON_RETRIEVALS"] == shell.record_dir
    assert str(tmp_path / "retrievals" / "t") in shell.description
    assert sealed._running is shell._running


def test_shell_copy_mounts_no_retrievals_directory(tmp_path):
    box = _RecordingSandbox()
    shell = _shell(tmp_path, box)
    asyncio.run(shell.run(command="ls"))
    asyncio.run(shell.without_retrievals().run(command="ls"))
    assert box.calls[0]["extra_read_only"] == [shell.record_dir]
    assert box.calls[1]["extra_read_only"] == [None]
    assert "SHELDON_RETRIEVALS" not in box.calls[1]["env"]


def test_view_drops_recall_and_still_records_its_own_calls(tmp_path):
    async def _labs(**_kw: Any) -> ProbeResult:
        return ProbeResult(summary="labs")

    labs = CallableProbe("get_lab_results", "labs", _labs)
    tools = ProbeSet([labs, _shell(tmp_path)])
    tools.add(RecallProbe(tools.record))
    tools.record_dir = tmp_path / "retrievals" / "t"
    sealed = tools.without_retrievals()
    assert sorted(sealed.probes) == ["get_lab_results", "run_shell"]
    assert sealed.probes["run_shell"] is not tools.probes["run_shell"]
    assert sealed.probes["get_lab_results"] is labs
    asyncio.run(sealed.dispatch("get_lab_results", {}))
    assert [r.id for r in tools.record] == ["r1"] and len(sealed.history) == 1 and tools.history == []
    assert (tmp_path / "retrievals" / "t" / "r1.json").exists()


def _run(tmp_path, **params):
    tools = ProbeSet([_shell(tmp_path)])
    tools.record_dir = tmp_path / "retrievals" / "t"
    return SimpleNamespace(ctx=SimpleNamespace(tools=tools), param=lambda k, d=None: params.get(k, d))


def test_only_blind_runners_get_the_view_and_only_when_asked(tmp_path):
    rule = SimpleNamespace(score_group="", better="")
    name = SimpleNamespace(score_group="drug", better="name")
    score = SimpleNamespace(score_group="drug", better="higher")
    assert atomic_tests.is_blind(rule) and atomic_tests.is_blind(name) and not atomic_tests.is_blind(score)
    default = _run(tmp_path)
    assert atomic_tests.run_tools(default, rule) is None
    sealed = _run(tmp_path, blind_test_runs_see_retrievals=False)
    for t in (rule, name):
        view = atomic_tests.run_tools(sealed, t)
        assert view.probes["run_shell"].record_dir is None
    assert atomic_tests.run_tools(sealed, score) is None
    no_tools = SimpleNamespace(ctx=SimpleNamespace(tools=None), param=lambda k, d=None: False)
    assert atomic_tests.run_tools(no_tools, rule) is None
