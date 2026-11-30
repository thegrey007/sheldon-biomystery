"""The settle stop with `settle_key: model_check`: one model call decides whether two interim answers are the same."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from sheldon.core.types import Task, Usage
from sheldon.methods.sheldon import loop, stages
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import SUBMIT_SCHEMAS, SameAnswerOut


class Budget:
    max_rounds = None
    spent = SimpleNamespace(cost_usd=0.0)

    def reason(self):
        return None

    def usd_left(self):
        return None

    def start_round(self):
        pass

    def ok(self):
        return True


def run_loop(monkeypatch, answers, replies, **params):
    """Run the loop with scripted interim answers and scripted replies of the same-answer call."""
    calls: list[str] = []
    events: list[tuple[str, dict]] = []
    state = SimpleNamespace(close_round=lambda: None, best=lambda: None, of=lambda _s: [],
                            observations=[], snapshot=lambda: {})
    ctx = SimpleNamespace(budget=Budget(), benchmark=SimpleNamespace(),
                          trace=SimpleNamespace(log=lambda kind, **kw: events.append((kind, kw))))
    answers, replies = list(answers), list(replies)

    def make_run(ctx, task, param):
        return SimpleNamespace(ctx=ctx, task=task, param=param, state=state, round=0)

    async def round_staged(_run):
        calls.append("round")
        return Usage(calls=1), True

    async def interim_answer(_run):
        calls.append("interim")
        return answers.pop(0), Usage(calls=1)

    async def staged(_run, step):
        calls.append(step.tag)
        return SimpleNamespace(parsed=replies.pop(0), usage=Usage(calls=1), retrievals=[], stopped_by=None)

    async def finalize(_run):
        calls.append("finalize")
        return ["answer"], Usage(calls=1)

    async def nothing(_run):
        return Usage()

    monkeypatch.setattr(loop, "Run", make_run)
    monkeypatch.setattr(loop, "round_staged", round_staged)
    monkeypatch.setattr(loop, "interim_answer", interim_answer)
    monkeypatch.setattr(loop, "staged", staged)
    monkeypatch.setattr(loop, "finalize", finalize)
    monkeypatch.setattr(loop.stages, "same_answer_step",
                        lambda _run, earlier, later: SimpleNamespace(tag="same_answer", earlier=earlier, later=later))
    monkeypatch.setattr(loop.resume, "apply", lambda _run: 0)
    monkeypatch.setattr(loop.stages, "plan", nothing)
    monkeypatch.setattr(loop.candidate_analysis, "measure_seed", nothing)
    task = Task(id="t", benchmark="b", question="Which samples form each group?", answer=None)
    pred = asyncio.run(loop.Sheldon(**params).run(task, ctx))
    return calls, events, pred


def same(value: bool) -> SameAnswerOut:
    return SameAnswerOut(reason="scripted", same=value)


def test_model_check_stops_when_the_model_says_same(monkeypatch):
    calls, events, pred = run_loop(monkeypatch, ["A: S1, S2", "A: S1, S2", "never asked"], [same(True)],
                                   rounds=4, settle_rounds=1, settle_key="model_check")
    assert calls == ["round", "interim", "round", "interim", "same_answer", "finalize"]
    assert pred.extra["stop_reason"] == "settled"
    checks = [kw for kind, kw in events if kind == "settle.same_answer"]
    assert checks == [{"round": 2, "same": True, "reason": "scripted", "stopped_by": None}]


def test_settle_ends_run_false_keeps_every_check_and_runs_to_the_round_cap(monkeypatch):
    calls, events, pred = run_loop(monkeypatch, ["A: S1", "A: S1", "A: S1"], [same(True), same(True)],
                                   rounds=3, settle_rounds=1, settle_key="model_check", settle_ends_run=False)
    assert calls == ["round", "interim", "round", "interim", "same_answer",
                     "round", "interim", "same_answer", "finalize"]
    assert pred.extra["stop_reason"] == "max_rounds"
    assert [kw["round"] for kind, kw in events if kind == "settle.would_stop"] == [2, 3]


def test_model_check_continues_when_the_model_says_different(monkeypatch):
    calls, _events, pred = run_loop(monkeypatch, ["A: S1", "A: S2", "A: S3"], [same(False), same(False)],
                                    rounds=3, settle_rounds=1, settle_key="model_check")
    assert calls.count("same_answer") == 2 and calls[-1] == "finalize"
    assert pred.extra["stop_reason"] == "max_rounds"


def test_model_check_counts_an_unreadable_reply_as_different(monkeypatch):
    _calls, events, pred = run_loop(monkeypatch, ["A: S1", "A: S1"], [None],
                                    rounds=2, settle_rounds=1, settle_key="model_check")
    assert pred.extra["stop_reason"] == "max_rounds"
    assert [kw["same"] for kind, kw in events if kind == "settle.same_answer"] == [False]


def test_model_check_makes_no_call_for_a_blank_answer(monkeypatch):
    calls, events, pred = run_loop(monkeypatch, ["", "A: S1"], [],
                                   rounds=2, settle_rounds=1, settle_key="model_check")
    assert "same_answer" not in calls and pred.extra["stop_reason"] == "max_rounds"
    assert [kw["reason"] for kind, kw in events if kind == "settle.same_answer"] == ["blank answer"]


def test_model_check_with_two_settle_rounds_needs_two_same_replies_in_a_row(monkeypatch):
    calls, _events, pred = run_loop(monkeypatch, ["A", "A", "A", "A"], [same(True), same(False), same(True)],
                                    rounds=4, settle_rounds=2, settle_key="model_check")
    assert pred.extra["stop_reason"] == "max_rounds" and calls.count("same_answer") == 3
    calls, _events, pred = run_loop(monkeypatch, ["A", "A", "A"], [same(True), same(True)],
                                    rounds=4, settle_rounds=2, settle_key="model_check")
    assert pred.extra["stop_reason"] == "settled" and calls.count("round") == 3


def test_word_keys_make_no_call_and_keep_their_rule(monkeypatch):
    calls, _events, pred = run_loop(monkeypatch, ["Root.\n\nBasis: TPM.", "root\n\nAnother reason."], [],
                                    rounds=4, settle_rounds=1, settle_key="answer_block")
    assert "same_answer" not in calls and pred.extra["stop_reason"] == "settled"
    _calls, _events, pred = run_loop(monkeypatch, ["Root.\n\nBasis: TPM.", "root\n\nAnother reason."], [],
                                     rounds=2, settle_rounds=1)
    assert pred.extra["stop_reason"] == "max_rounds"
    _calls, _events, pred = run_loop(monkeypatch, ["", ""], [], rounds=2, settle_rounds=1)
    assert pred.extra["stop_reason"] == "max_rounds"


def test_unknown_settle_key_is_refused(monkeypatch):
    with pytest.raises(ValueError, match="unknown settle_key"):
        run_loop(monkeypatch, [], [], rounds=2, settle_rounds=1, settle_key="similar")


def test_same_answer_step_has_no_tools_and_carries_both_answers():
    run = SimpleNamespace(situation=lambda: "Which samples form each group?", deliverable=lambda: "",
                          ctx=SimpleNamespace(benchmark=SimpleNamespace()))
    step = stages.same_answer_step(run, "Group 1: S1, S2", "Group 1: S3, S4")
    assert step.allow_search is False and step.schema is SameAnswerOut and step.tag == "same_answer"
    prompt = render(step.template, **{**step.context, "tools": False})
    assert "Group 1: S1, S2" in prompt.user and "Group 1: S3, S4" in prompt.user
    assert "Which samples form each group?" in prompt.user
    assert "not sure, the answers are different" in prompt.system


def test_same_answer_schema_puts_the_reason_first_and_defaults_to_different():
    assert list(SameAnswerOut.model_json_schema()["properties"]) == ["reason", "same"]
    assert SameAnswerOut().same is False
    assert SUBMIT_SCHEMAS["submit_same_answer"] is SameAnswerOut


def test_settled_keeps_interim_answers_with_the_checked_answer_and_skips_finalize(monkeypatch):
    monkeypatch.setattr(loop, "answer_from_text", lambda _ctx, _task, text: text.strip() or None)
    calls, events, pred = run_loop(monkeypatch, ["A: S1, S2", "A: S1, S2"], [same(True)],
                                   rounds=4, settle_rounds=1, settle_key="model_check", settled_keeps_interim=True)
    assert calls == ["round", "interim", "round", "interim", "same_answer"]
    assert pred.answer == "A: S1, S2" and pred.usage.calls == 5
    assert [kw["source"] for kind, kw in events if kind == "finalize"] == ["interim"]


def test_settled_keeps_interim_is_off_by_default(monkeypatch):
    calls, _events, _pred = run_loop(monkeypatch, ["A: S1", "A: S1"], [same(True)],
                                     rounds=4, settle_rounds=1, settle_key="model_check")
    assert calls[-1] == "finalize"
