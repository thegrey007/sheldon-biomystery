"""SHELDON hands the task to one plain direct run when round 1 keeps and refines nothing."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import sheldon.methods.direct as direct_method
from sheldon.core.types import Prediction, Task, Usage
from sheldon.methods.sheldon import loop
from tests.test_round_check import Budget


def run_loop(monkeypatch, decisions, **params):
    calls: list[str] = []
    events: list[str] = []
    state = SimpleNamespace(close_round=lambda: None, best=lambda: None, of=lambda _s: [],
                            observations=[], snapshot=lambda: {})
    ctx = SimpleNamespace(budget=Budget(), benchmark=SimpleNamespace(),
                          trace=SimpleNamespace(log=lambda kind, **_kw: events.append(kind)))
    runs = []

    def make_run(ctx, task, param):
        run = SimpleNamespace(ctx=ctx, task=task, param=param, state=state, round=0, exploit_decisions={})
        runs.append(run)
        return run

    async def round_staged(run):
        calls.append("round")
        run.exploit_decisions = decisions
        return Usage(calls=1), True

    async def finalize(_run):
        calls.append("finalize")
        return ["sheldon answer"], Usage(calls=1)

    async def direct_run(self, task, ctx):
        calls.append("direct")
        return Prediction(task_id=task.id, answer="direct answer", attempts=["direct answer"], usage=Usage(calls=1))

    async def nothing(_run):
        return Usage()

    monkeypatch.setattr(loop, "Run", make_run)
    monkeypatch.setattr(loop, "round_staged", round_staged)
    monkeypatch.setattr(loop, "finalize", finalize)
    monkeypatch.setattr(direct_method.Direct, "run", direct_run)
    monkeypatch.setattr(loop.resume, "apply", lambda _run: 0)
    monkeypatch.setattr(loop.stages, "plan", nothing)
    monkeypatch.setattr(loop.candidate_analysis, "measure_seed", nothing)
    task = Task(id="t", benchmark="b", question="Which sample?", answer=None)
    pred = asyncio.run(loop.Sheldon(**params).run(task, ctx))
    return calls, events, pred


EMPTY = {"keep": [], "repair": [], "refine": [], "shelve": ["h1", "h2"]}
KEPT = {"keep": ["h1"], "repair": [], "refine": [], "shelve": ["h2"]}


def test_empty_round1_goes_to_direct(monkeypatch):
    calls, events, pred = run_loop(monkeypatch, EMPTY, rounds=4, fallback_direct_on_empty_round1=True)
    assert calls == ["round", "direct"] and "fallback.direct" in events
    assert pred.answer == "direct answer" and pred.extra["stop_reason"] == "fallback_direct"
    assert pred.usage.calls == 2


def test_kept_round1_runs_on(monkeypatch):
    calls, _events, pred = run_loop(monkeypatch, KEPT, rounds=3, fallback_direct_on_empty_round1=True)
    assert calls == ["round", "round", "round", "finalize"] and pred.answer == "sheldon answer"


def test_off_by_default(monkeypatch):
    calls, events, _pred = run_loop(monkeypatch, EMPTY, rounds=2)
    assert calls == ["round", "round", "finalize"] and "fallback.direct" not in events
