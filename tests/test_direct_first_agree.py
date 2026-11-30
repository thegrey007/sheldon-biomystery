"""`direct_first_agree`: two plain direct runs first; when their answers are the same, that answer ends the run
and no round opens; off by default."""

from __future__ import annotations

from sheldon.core.types import Usage
from sheldon.methods.sheldon import loop
from tests.test_fallback_direct import KEPT, run_loop


def with_check(monkeypatch, same):
    seen = []

    async def same_answer(_run, earlier, later, key):
        seen.append((earlier, later, key))
        return same, Usage(calls=1)

    monkeypatch.setattr(loop, "same_answer", same_answer)
    return seen


def test_same_direct_answers_end_the_run(monkeypatch):
    seen = with_check(monkeypatch, True)
    calls, events, pred = run_loop(monkeypatch, KEPT, rounds=3, direct_first_agree=True)
    assert calls == ["direct", "direct"] and "direct_first" in events
    assert seen == [("direct answer", "direct answer", loop.MODEL_CHECK)]
    assert pred.answer == "direct answer" and pred.extra["stop_reason"] == "direct_agree" and pred.usage.calls == 3


def test_different_direct_answers_run_sheldon(monkeypatch):
    with_check(monkeypatch, False)
    calls, _events, pred = run_loop(monkeypatch, KEPT, rounds=2, direct_first_agree=True)
    assert calls == ["direct", "direct", "round", "round", "finalize"] and pred.answer == "sheldon answer"
    assert pred.usage.calls == 2 + 1 + 2 + 1


def test_off_by_default(monkeypatch):
    calls, events, _pred = run_loop(monkeypatch, KEPT, rounds=1)
    assert calls == ["round", "finalize"] and "direct_first" not in events
