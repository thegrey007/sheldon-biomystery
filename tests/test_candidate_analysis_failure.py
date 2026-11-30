"""A local loop that raises ends only its own hypothesis."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from sheldon.core.types import Usage
from sheldon.methods.sheldon import candidate_analysis


class Refused(Exception):
    pass


def make_run(ids: list[str]) -> SimpleNamespace:
    shelved: dict[str, str] = {}
    events: list[tuple[str, dict]] = []
    state = SimpleNamespace(
        hypotheses={i: SimpleNamespace(id=i) for i in ids},
        shelve=lambda h, reason, _round: shelved.__setitem__(h.id, reason),
    )
    ctx = SimpleNamespace(trace=SimpleNamespace(log=lambda kind, **kw: events.append((kind, kw))))
    return SimpleNamespace(state=state, ctx=ctx, round=1, param=lambda _k, default=None: default,
                           shelved=shelved, events=events)


def fake_one(refused: set[str], finished: list[str]):
    async def one(_run, h):
        if h.id in refused:
            raise Refused(f"{h.id} flagged")
        await asyncio.sleep(0.05)
        finished.append(h.id)
        return Usage(calls=1, cost_usd=0.5)
    return one


def test_other_loops_finish_after_one_raises(monkeypatch):
    finished: list[str] = []
    monkeypatch.setattr(candidate_analysis, "one", fake_one({"h1"}, finished))
    run = make_run(["h1", "h2", "h3"])
    usage = asyncio.run(candidate_analysis.run_all(run, ["h1", "h2", "h3"]))
    assert sorted(finished) == ["h2", "h3"]
    assert usage.calls == 2
    assert list(run.shelved) == ["h1"] and "Refused" in run.shelved["h1"]
    assert [kw["hypothesis"] for kind, kw in run.events if kind == "candidate_analysis.failed"] == ["h1"]


def test_round_raises_when_every_loop_raises(monkeypatch):
    monkeypatch.setattr(candidate_analysis, "one", fake_one({"h1", "h2"}, []))
    run = make_run(["h1", "h2"])
    with pytest.raises(Refused):
        asyncio.run(candidate_analysis.run_all(run, ["h1", "h2"]))


def test_sequential_loops_also_go_on(monkeypatch):
    finished: list[str] = []
    monkeypatch.setattr(candidate_analysis, "one", fake_one({"h1"}, finished))
    run = make_run(["h1", "h2"])
    run.param = lambda key, default=None: False if key == "candidate_analysis_concurrent" else default
    asyncio.run(candidate_analysis.run_all(run, ["h1", "h2"]))
    assert finished == ["h2"]
