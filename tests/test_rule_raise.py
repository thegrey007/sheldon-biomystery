"""`rule_raise` (with `contender_update: bayes`): a rule may list `raise`, the pieces its answer fits better than
most others; a raised piece weighs `bayes_raise` (1.5) where a kept piece weighs 1. Off, nothing changes."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes, rule_judge
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon import final_contenders as fc
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import (
    SUBMIT_TESTS_NET,
    AtomicTestsNetOut,
    AtomicTestsOut,
    RuleJudgeRowOut,
    with_raise,
)
from sheldon.methods.sheldon.state import State
from tests.test_atomic_tests import _answer, _draft
from tests.test_bayes import _bay, _four, _test
from tests.test_contenders import _run

NOTE = "the drop is not specific to any candidate"


def _raised_test(run, rules, r=1.0, fired="r1", answer="yes"):
    """A test written through the `rule_raise` form, answered (rule `fired`) and checked with reliability r."""
    form = with_raise(AtomicTestsOut)(tests=[_draft("is it so?", rules)])
    [tid] = at.apply_tests(run, form)
    t = run.state.atests[tid]
    _answer(run, t, answer, fired)
    t.reliability = r
    return t


# ---- the switch ----

def test_rule_raise_needs_bayes():
    with pytest.raises(ValueError, match="rule_raise without contender_update: bayes"):
        _run("q", expect_grades=True, contender_set=True, atomic_tests=True, rule_raise=True)


def test_rule_raise_off_keeps_the_writer_schema_and_prompt():
    run = _bay(bayes_score="row")
    _four(run)
    step = at.tests_step(run)
    assert step.schema is AtomicTestsNetOut and step.tool is SUBMIT_TESTS_NET
    assert '"raise"' not in json.dumps(step.tool["input_schema"])
    off = render("tests", **step.context)
    assert "one of three outcomes" in off.system and "- raise:" not in off.system
    explicit = _bay(bayes_score="row", rule_raise=False)
    _four(explicit)
    same = at.tests_step(explicit)
    assert same.schema is AtomicTestsNetOut and render("tests", **same.context) == off

    on = _bay(bayes_score="row", rule_raise=True)
    _four(on)
    step_on = at.tests_step(on)
    assert step_on.schema is with_raise(AtomicTestsNetOut) and step_on.tool["name"] == "submit_tests"
    assert "raise" in step_on.schema.model_json_schema()["$defs"]["RuleDraftRaise"]["properties"]
    text = render("tests", **step_on.context)
    assert "one of four outcomes" in text.system and "- raise:" in text.system and "(1.5)" in text.system
    kept = [x for x in text.system.splitlines() if not x.lstrip().startswith("- raise:")]
    assert "\n".join(kept).replace("one of four outcomes", "one of three outcomes") == off.system
    assert text.user == off.user


def test_rule_raise_off_keeps_the_share_writer_prompt():
    run = _bay()
    _four(run)
    off = render("tests", **at.tests_step(run).context).system
    on = _bay(rule_raise=True)
    _four(on)
    text = render("tests", **at.tests_step(on).context).system
    assert "- raise:" not in off and "The piece gains when this answer comes up" in text
    assert "\n".join(x for x in text.splitlines() if not x.lstrip().startswith("- raise:")) == off


# ---- the numbers ----

def test_likelihood_with_raise():
    t = SimpleNamespace(rules=[{"id": "r1", "rule_out": [], "weaken": [], "raise": ["p"]},
                               {"id": "r2", "rule_out": [], "weaken": ["p"]}])
    assert bayes.likelihood(t, "p", 0.35, 0.05, 1.5) == pytest.approx({"r1": 1.5 / 1.85, "r2": 0.35 / 1.85})
    assert bayes.likelihood(t, "p", 0.35, 0.05) == pytest.approx({"r1": 1 / 1.35, "r2": 0.35 / 1.35})
    assert bayes.likelihood(t, "q", 0.35, 0.05, 1.5) == {"r1": 0.5, "r2": 0.5}


def test_a_raised_piece_gains_in_row_mode():
    for r, wr in ((1.0, 1.5), (0.6, 1.5), (0.6, 2.0)):
        run = _bay(bayes_score="row", rule_raise=True, bayes_raise=wr)
        ids, _ = _four(run)
        t = _raised_test(run, [{"when": "yes", "raise": [ids["tomato"]]}, {"when": "no", "rule_out": [ids["tomato"]]}],
                         r=r)
        assert t.rules[0]["raise"] == [ids["tomato"]] and t.rules[1]["raise"] == []
        assert bayes.row_weight(t, ids["tomato"], 0.35, 0.05, wr=wr) == wr
        ch = bayes.chances(run)
        assert ch[ids["tomato"]] / ch[ids["C"]] == pytest.approx(r * wr + (1 - r))
        assert ch[ids["tomato"]] > ch[ids["C"]] == pytest.approx(ch[ids["A"]])
    off = _bay(bayes_score="row")
    oids, _ = _four(off)
    t = _raised_test(off, [{"when": "yes", "raise": [oids["tomato"]]}, {"when": "no", "rule_out": [oids["tomato"]]}])
    assert t.rules[0]["raise"] == []
    assert bayes.chances(off)[oids["tomato"]] == pytest.approx(bayes.chances(off)[oids["C"]])


def test_a_raise_moves_the_share_chances_and_the_info_gain():
    run = _bay(rule_raise=True)
    ids, _ = _four(run)
    rules = [{"when": "yes", "raise": [ids["tomato"]]}, {"when": "no"}]
    t = _raised_test(run, rules)
    assert at.info(run) and bayes.info_gain(run, t, ct.shares(run), 1.0) > 0
    assert bayes.chances(run)[ids["tomato"]] > bayes.chances(run)[ids["C"]]
    off = _bay()
    oids, _ = _four(off)
    to = _raised_test(off, [{"when": "yes", "raise": [oids["tomato"]]}, {"when": "no"}])
    assert bayes.info_gain(off, to, ct.shares(off), 1.0) == pytest.approx(0.0)


def test_a_raise_counts_as_a_move_in_the_form_checks():
    run = _bay(rule_raise=True)
    ids, _ = _four(run)
    need = at._need_tests(run)
    only_up = with_raise(AtomicTestsNetOut)(tests=[_draft("is it so?", [{"when": "yes", "raise": [ids["tomato"]]},
                                                                       {"when": "no"}], measures="m")])
    assert "changes nothing" not in (need(only_up) or "")
    every = with_raise(AtomicTestsNetOut)(tests=[_draft("is it so?", [{"when": "yes", "raise": [ids["tomato"]]},
                                                                     {"when": "no", "raise": [ids["tomato"]]}],
                                                        measures="m")])
    assert "raises" in (at._need_tests(run)(every) or "")
    off = _bay()
    oids, _ = _four(off)
    flat = with_raise(AtomicTestsNetOut)(tests=[_draft("is it so?", [{"when": "yes", "raise": [oids["tomato"]]},
                                                                     {"when": "no"}], measures="m")])
    assert "changes nothing" in (at._need_tests(off)(flat) or "")


def test_tied_leaders_split_by_a_raise():
    up, down = ["a"], ["b"]
    assert at.splits([([], [], up), ([], [], down)], "a", "b")
    assert not at.splits([([], []), ([], [])], "a", "b")


# ---- the judge ----

def test_the_row_judge_keeps_and_sets_the_raise_value():
    run = _bay(bayes_score="row", rule_raise=True, rule_judge="row")
    ids, _ = _four(run)
    t = _raised_test(run, [{"when": "yes", "raise": [ids["tomato"]], "weaken": [ids["C"]]},
                           {"when": "no", "rule_out": [ids["tomato"]]}])
    run.state.observations[t.observation].limits = NOTE
    p = render("rule_judge", **rule_judge.judge_step(run, [t]).context)
    assert "1.5: " in p.user and "1.5 = this answer fits the candidate better" in p.system
    assert "You cannot push a candidate up" not in p.system
    keep = RuleJudgeRowOut(tests=[{"test": t.id, "verdict": "keep"}])
    assert rule_judge.apply_judge(run, keep, [t]) == [] and not t.judged_row
    ch = bayes.chances(run)
    assert ch[ids["tomato"]] / ch[ids["A"]] == pytest.approx(1.5)
    edit = RuleJudgeRowOut(tests=[{"test": t.id, "verdict": "edit", "quote": "not specific to any candidate",
                                   "row": [{"candidate": ids["A"], "weight": 1.6},
                                           {"candidate": ids["C"], "weight": 0.66}]}])
    assert rule_judge.apply_judge(run, edit, [t]) == [t.id]
    assert t.judged_row[ids["A"]] == 1.5 and t.judged_row[ids["C"]] == 0.7 and t.judged_row[ids["tomato"]] == 1.0

    capped = _bay(bayes_score="row", rule_raise=True, rule_judge="row", judge_values=[1, 0.7])
    cids, _ = _four(capped)
    tc = _raised_test(capped, [{"when": "yes", "raise": [cids["tomato"]]}, {"when": "no", "rule_out": [cids["tomato"]]}])
    capped.state.observations[tc.observation].limits = NOTE
    two = RuleJudgeRowOut(tests=[{"test": tc.id, "verdict": "edit", "quote": "not specific to any candidate",
                                  "row": [{"candidate": cids["A"], "weight": 1.4}, {"candidate": cids["tomato"], "weight": 1.5}]}])
    rule_judge.apply_judge(capped, two, [tc])
    assert tc.judged_row[cids["A"]] == 1.5 and tc.judged_row[cids["tomato"]] == 1.5

    off = _bay(bayes_score="row", rule_judge="row")
    oids, orules = _four(off)
    to = _test(off, orules)
    off.state.observations[to.observation].limits = NOTE
    po = render("rule_judge", **rule_judge.judge_step(off, [to]).context)
    assert "You cannot push a candidate up" in po.system and "raises" not in po.user
    up = RuleJudgeRowOut(tests=[{"test": to.id, "verdict": "edit", "quote": "not specific to any candidate",
                                 "row": [{"candidate": oids["A"], "weight": 1.6}, {"candidate": oids["C"], "weight": 0.7}]}])
    rule_judge.apply_judge(off, up, [to])
    assert to.judged_row[oids["A"]] == 1.0


# ---- old rules ----

def test_a_rule_without_raise_still_works():
    run = _bay(bayes_score="row", rule_raise=True, finalize="contenders")
    ids, rules = _four(run)
    t = _test(run, rules)
    for r in t.rules:
        r.pop("raise", None)
    ch = bayes.chances(run)
    assert ch[ids["tomato"]] / ch[ids["A"]] == pytest.approx(1 / 0.05)
    assert bayes.covered(t) == {ids["A"], ids["B"], ids["tomato"], ids["C"]}
    assert at._groups_of(run, t) == ["fruit"] and at._test_splits(t, ids["A"], ids["tomato"])
    assert bayes.info_gain(run, t, ct.shares(run), 1.0) >= 0
    assert "rules out" in run.state.render_atests() and "raises" not in run.state.render_atests()
    assert "raises" not in fc.tests_text(run)
    back = State.restore(json.loads(json.dumps(run.state.snapshot())))
    assert back.atests[t.id].rules == t.rules


def test_raised_pieces_are_shown():
    run = _bay(bayes_score="row", rule_raise=True, finalize="contenders")
    ids, _ = _four(run)
    _raised_test(run, [{"when": "yes", "raise": [ids["tomato"]]}, {"when": "no", "rule_out": [ids["tomato"]]}])
    assert "raises tomato" in run.state.render_atests() and "raises tomato" in fc.tests_text(run)
