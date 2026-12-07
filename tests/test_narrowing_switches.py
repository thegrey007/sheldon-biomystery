"""`pick_fixed_r`, `bayes_rule_out` in the prompts, and `row_favoured` (config 73)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import frozen_pipeline as fp

from sheldon import smoke
from sheldon.methods.sheldon import bayes


def _run(**params):
    tests = {f"t{i}": SimpleNamespace(reliability=0.0) for i in range(7)}
    return SimpleNamespace(state=SimpleNamespace(atests=tests), param=lambda k, d=None: params.get(k, d))


def test_fixed_r_ignores_the_old_tests():
    assert bayes.expected_r(_run()) == 0.0  # the recsvh stall: seven zero-trust tests
    assert bayes.expected_r(_run(pick_fixed_r=True)) == 0.8
    assert bayes.expected_r(_run(pick_fixed_r=True, bayes_expect_r=0.6)) == 0.6


def _test(judged=None):
    rules = [{"id": "r1", "when": "yes", "rule_out": ["c"], "weaken": ["b"]},
             {"id": "r2", "when": "no", "rule_out": ["a"], "weaken": []}]
    return SimpleNamespace(rules=rules, fired="r1", judged_row=judged, reliability=1.0)


def test_favoured_pieces_gain_and_others_keep_their_number():
    t = _test()
    got = {p: bayes.row_weight(t, p, 0.7, 0.3, 1.25) for p in "abcd"}
    assert got == {"a": 1.25, "b": 0.7, "c": 0.3, "d": 1.0}  # a: named by r2, kept by r1; d: named by no rule
    assert {p: bayes.row_weight(t, p, 0.7, 0.3) for p in "abcd"} == {"a": 1.0, "b": 0.7, "c": 0.3, "d": 1.0}


def test_judged_rows_take_the_factor_unless_neutral():
    assert bayes.row_weight(_test({"a": 0.75, "b": 0.7, "c": 0.3}), "a", 0.7, 0.3, 1.25) == 0.75 * 1.25
    neutral = _test({"a": 1.0, "b": 1.0, "c": 1.0, "d": 1.0})
    assert all(bayes.row_weight(neutral, p, 0.7, 0.3, 1.25) == 1.0 for p in "abcd")


def test_scored_row_uses_the_run_params():
    run = SimpleNamespace(param=lambda k, d=None: {"bayes_weaken": 0.7, "bayes_rule_out": 0.3,
                                                   "row_favoured": 1.25}.get(k, d))
    assert bayes.scored_row(run, _test(), list("abcd")) == {"a": 1.25, "b": 0.7, "c": 0.3, "d": 1.0}


async def _requests(params):
    from sheldon.core import llm as llm_mod

    rec = fp.Recorder()
    real = llm_mod.FakeLLM

    class RecordingFakeLLM(real):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            rec.attach(self)

    smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = RecordingFakeLLM, fp.tools_for, fp.plain
    try:
        summary = await smoke.run("staged", params=params)
    finally:
        smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = real, fp._ORIG_TOOLS, fp._ORIG_PLAIN
    assert not summary.get("errors")
    return rec.calls


def _text(call) -> str:
    return json.dumps(json.loads(call["text"]))


async def test_the_prompts_follow_the_rule_out_number():
    base = fp.arm_params("62a")
    calls = await _requests({**base, "pick_fixed_r": True, "bayes_rule_out": 0.3, "row_favoured": 1.25})
    writers = [c for c in calls if "submit_tests" in c["stage"]]
    assert writers and all("ruled out (0.3)" in _text(c) and "(0.05)" not in _text(c) for c in writers)
    judges = [c for c in calls if "RuleJudge" in c["stage"]]
    assert judges and all("0.7 or 0.3" in _text(c) for c in judges)
    calls = await _requests(base)
    writers = [c for c in calls if "submit_tests" in c["stage"]]
    assert writers and all("ruled out (0.05)" in _text(c) for c in writers)
    assert not any("0.7 or 0.3" in _text(c) for c in calls)
