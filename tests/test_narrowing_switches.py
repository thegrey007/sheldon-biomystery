"""`pick_fixed_r`, `row_favoured`, `row_numbers_in_prompts` and `bayes_rule_out` in the prompts: the narrowing
fixes of the partner's config 73."""

from __future__ import annotations

import json
from types import SimpleNamespace

import frozen_pipeline as fp

from sheldon import smoke
from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes, rule_judge
from sheldon.methods.sheldon.prompts import render
from tests.test_atomic_tests import _at, _pool
from tests.test_bayes import _row_run, _test as _bayes_test

def _params(**params):
    return lambda k, d=None: params.get(k, d)


def _zero_trust_run(**params):
    tests = {f"t{i}": SimpleNamespace(reliability=0.0) for i in range(7)}
    return SimpleNamespace(state=SimpleNamespace(atests=tests), param=_params(**params))


def test_fixed_r_ignores_the_tests_already_checked():
    assert bayes.expected_r(_zero_trust_run()) == 0.0
    assert bayes.expected_r(_zero_trust_run(pick_fixed_r=True)) == 0.8
    assert bayes.expected_r(_zero_trust_run(pick_fixed_r=True, bayes_expect_r=0.6)) == 0.6


def _two_rule_test(judged=None):
    rules = [{"id": "r1", "when": "yes", "rule_out": ["c"], "weaken": ["b"]},
             {"id": "r2", "when": "no", "rule_out": ["a"], "weaken": []}]
    return SimpleNamespace(rules=rules, fired="r1", judged_row=judged, reliability=1.0)


def test_a_favoured_piece_gains_and_the_others_keep_their_number():
    t = _two_rule_test()
    assert {p: bayes.row_weight(t, p, 0.7, 0.3, fav=1.25) for p in "abcd"} == {"a": 1.25, "b": 0.7, "c": 0.3, "d": 1.0}
    assert {p: bayes.row_weight(t, p, 0.7, 0.3) for p in "abcd"} == {"a": 1.0, "b": 0.7, "c": 0.3, "d": 1.0}


def test_a_judged_row_takes_the_factor_unless_it_is_neutral():
    assert bayes.row_weight(_two_rule_test({"a": 0.75, "b": 0.7, "c": 0.3}), "a", 0.7, 0.3, fav=1.25) == 0.75 * 1.25
    neutral = _two_rule_test(dict.fromkeys("abcd", 1.0))
    assert all(bayes.row_weight(neutral, p, 0.7, 0.3, fav=1.25) == 1.0 for p in "abcd")


def test_scored_row_reads_the_run_params():
    run = SimpleNamespace(param=_params(bayes_weaken=0.7, bayes_rule_out=0.3, row_favoured=1.25))
    assert bayes.scored_row(run, _two_rule_test(), list("abcd")) == {"a": 1.25, "b": 0.7, "c": 0.3, "d": 1.0}


def test_row_favoured_moves_the_chances_only_when_set():
    off, ids, rules = _row_run()
    _bayes_test(off, rules)
    on, ids_on, rules_on = _row_run(row_favoured=1.25)
    _bayes_test(on, rules_on)
    favoured = [p for p in ids_on.values() if bayes.favoured(on.state.atests[next(iter(on.state.atests))], p)]
    assert favoured
    before, after = bayes.chances(off), bayes.chances(on)
    names = {v: k for k, v in ids_on.items()}
    assert all(after[p] > before[ids[names[p]]] for p in favoured)


def test_the_writer_prompt_names_the_numbers_the_config_sets_or_both_under_the_switch():
    run = _at(contender_update="bayes", bayes_score="row")
    _pool(run, 3)
    plain = render("tests", **at.tests_step(run).context).system
    assert "ruled out (0.05)" in plain
    for switch in (False, True):
        on = _at(contender_update="bayes", bayes_score="row", bayes_rule_out=0.3, bayes_weaken=0.7,
                 row_numbers_in_prompts=switch)
        _pool(on, 3)
        text = render("tests", **at.tests_step(on).context).system
        assert "ruled out (0.3)" in text and "ruled out (0.05)" not in text and "the answer (0.7)" in text


def test_the_judge_prompt_names_a_rule_out_other_than_0_05():
    for switch in (False, True):
        run, ids, rules = _row_run(rule_judge="row", judge_values=[1, 0.7], bayes_rule_out=0.3,
                                   row_numbers_in_prompts=switch)
        t = _bayes_test(run, rules)
        p = render("rule_judge", **rule_judge.judge_step(run, [t]).context).system
        assert "0.7 or 0.3" in p and "A row may also hold 0.3" in p
    run, ids, rules = _row_run(rule_judge="row", judge_values=[1, 0.7], row_numbers_in_prompts=True)
    t = _bayes_test(run, rules)
    assert "0.7 or" not in render("rule_judge", **rule_judge.judge_step(run, [t]).context).system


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
