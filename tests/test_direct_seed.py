"""SHELDON files the answer of one plain direct run as a pending round-1 hypothesis when `direct_seed` is on."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import sheldon.methods.direct as direct_method
from sheldon.core.types import Prediction, Task, Usage
from sheldon.methods.sheldon import loop
from sheldon.methods.sheldon.state import PENDING, State


def seeded(monkeypatch, answer: str):
    events: list[tuple[str, dict]] = []
    ctx = SimpleNamespace(trace=SimpleNamespace(log=lambda kind, **kw: events.append((kind, kw))))
    run = SimpleNamespace(task=Task(id="t", benchmark="b", question="Which sample?", answer=None), ctx=ctx,
                          state=State())

    async def direct_run(self, task, ctx):
        return Prediction(task_id=task.id, answer=answer, attempts=[answer], usage=Usage(calls=1))

    monkeypatch.setattr(direct_method.Direct, "run", direct_run)
    usage = asyncio.run(loop.seed_from_direct(run))
    return run.state, events, usage


def test_direct_answer_becomes_pending_hypothesis(monkeypatch):
    state, events, usage = seeded(monkeypatch, "Sample 3 is the tumour")
    pending = state.of(PENDING)
    assert [h.statement for h in pending] == ["The answer is: Sample 3 is the tumour"]
    assert pending[0].born == 1 and usage.calls == 1
    assert events == [("direct_seed", {"hypothesis": pending[0].id, "chars": 22})]


def test_structured_direct_answer_is_stated_as_json(monkeypatch):
    state, _events, _usage = seeded(monkeypatch, [[1, 0], [0, 1]])
    assert [h.statement for h in state.of(PENDING)] == ["The answer is: [[1, 0], [0, 1]]"]


def test_empty_direct_answer_files_nothing(monkeypatch):
    state, events, _usage = seeded(monkeypatch, "   ")
    assert state.of(PENDING) == [] and events == [("direct_seed", {"hypothesis": None, "chars": 0})]


def test_long_direct_answer_is_cut(monkeypatch):
    state, _events, _usage = seeded(monkeypatch, "x" * 5000)
    assert len(state.of(PENDING)[0].statement) == len("The answer is: ") + loop.DIRECT_SEED_MAX_CHARS


def test_loop_seeds_only_when_asked(monkeypatch):
    from tests.test_fallback_direct import KEPT, run_loop

    seeds: list[str] = []

    async def seed(_run):
        seeds.append("seed")
        return Usage(calls=1)

    monkeypatch.setattr(loop, "seed_from_direct", seed)
    _calls, _events, pred = run_loop(monkeypatch, KEPT, rounds=1, direct_seed=True)
    assert seeds == ["seed"] and pred.usage.calls == 3
    run_loop(monkeypatch, KEPT, rounds=1)
    assert seeds == ["seed"]
