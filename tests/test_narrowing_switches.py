"""`pick_fixed_r`, `row_favoured` and `row_numbers_in_prompts`: the narrowing fixes of the partner's config 73."""

from __future__ import annotations

from types import SimpleNamespace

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


def test_the_writer_prompt_names_the_config_numbers_only_under_the_switch():
    run = _at(contender_update="bayes", bayes_score="row", bayes_rule_out=0.3, bayes_weaken=0.7)
    _pool(run, 3)
    off = render("tests", **at.tests_step(run).context).system
    assert "ruled out (0.05)" in off and "ruled out (0.3)" not in off
    on = _at(contender_update="bayes", bayes_score="row", bayes_rule_out=0.3, bayes_weaken=0.7,
             row_numbers_in_prompts=True)
    _pool(on, 3)
    text = render("tests", **at.tests_step(on).context).system
    assert "ruled out (0.3)" in text and "ruled out (0.05)" not in text and "the answer (0.7)" in text


def test_the_judge_prompt_names_the_rule_out_only_under_the_switch():
    for switch, expect in ((False, False), (True, True)):
        run, ids, rules = _row_run(rule_judge="row", judge_values=[1, 0.7], bayes_rule_out=0.3,
                                   row_numbers_in_prompts=switch)
        t = _bayes_test(run, rules)
        p = render("rule_judge", **rule_judge.judge_step(run, [t]).context).system
        assert ("0.7 or 0.3" in p) is expect and ("A row may also hold 0.3" in p) is expect
    run, ids, rules = _row_run(rule_judge="row", judge_values=[1, 0.7], row_numbers_in_prompts=True)
    t = _bayes_test(run, rules)
    assert "0.7 or" not in render("rule_judge", **rule_judge.judge_step(run, [t]).context).system
