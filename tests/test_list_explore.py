"""`list_explore` (config 76a: the first list is built from analysis, at least 3 methods, at most 20 guesses)
and `judge_add` (config 76b: the judge may add a candidate at a chance it names)."""

from __future__ import annotations

import pytest

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes, rule_judge
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import (
    FreeResultOut,
    FreeTestsOut,
    RuleJudgeRowFreeAddOut,
    RuleJudgeRowFreeOut,
)
from tests.test_bayes import _bay
from tests.test_contenders import _list

FREE = dict(free_tests=True, bayes_score="row", rule_judge="row", judge_values=[1, 0.7, 0.3], n_tests=5,
            contender_k=5, contender_fixed_list=True)
EXPLORE = dict(list_explore=True, list_max=20, list_methods=3)


def _form(step, n, methods=3, group="share"):
    return step.schema(groups=[{"name": group, "answers": "the share"}],
                       pieces=[{"group": group, "statement": f"It is {i}%", "value": f"{i}%"} for i in range(n)],
                       methods=[{"method": f"method {i}", "answer": f"{70 + i}%"} for i in range(methods)])


def test_the_explore_prompt_shows_only_with_the_switch():
    on = render("contenders", **ct.contenders_step(_bay(**FREE, **EXPLORE)).context).system
    assert on.startswith("You analyse the data and list your best guesses at the answer.")
    assert "at least 3 different reasonable methods" in on and "at most 20 values in each group" in on
    assert "do not test them yet" not in on and "cast a very wide net" not in on
    assert "This list is final: later rounds test these guesses" in on
    off = render("contenders", **ct.contenders_step(_bay(**FREE)).context).system
    assert "best guesses" not in off and "do not test them yet" in off and "cast a very wide net" in off
    add = render("contenders", **ct.contenders_step(_bay(**FREE, **EXPLORE, judge_add=True)).context).system
    assert "apart from values the judge adds from test results" in add


def test_fewer_than_three_methods_is_sent_back_once():
    step = ct.contenders_step(_bay(**FREE, **EXPLORE))
    assert "methods" in step.schema.model_fields
    assert "at least 3 different reasonable methods" in step.require(_form(step, 10, methods=2))
    assert step.require(_form(step, 10, methods=2)) is None
    assert ct.contenders_step(_bay(**FREE)).schema.model_fields.get("methods") is None


def test_over_twenty_is_sent_back_once_then_cut():
    run = _bay(**FREE, **EXPLORE)
    step = ct.contenders_step(run)
    form = _form(step, 25)
    assert "more than 20 pieces" in step.require(form)
    assert step.require(form) is None
    ct.apply_contenders(run, form)
    assert len(run.state.pieces("share")) == 20
    assert [m["answer"] for m in run.state.list_methods] == ["70%", "71%", "72%"]


def test_a_question_that_lists_its_options_is_never_cut(monkeypatch):
    run = _bay(**FREE, **EXPLORE)
    monkeypatch.setattr(ct, "offered", lambda q: [f"{i}%" for i in range(25)])
    step = ct.contenders_step(run)
    assert "more than 20" not in (step.require(_form(step, 25)) or "")
    ct.apply_contenders(run, _form(step, 25))
    assert len(run.state.pieces("share")) == 25


def test_the_methods_reach_finalize():
    from sheldon.methods.sheldon.stages import final_contenders_step  # noqa: PLC0415

    run = _bay(**FREE, **EXPLORE, finalize="contenders")
    step = ct.contenders_step(run)
    ct.apply_contenders(run, _form(step, 5))
    p = render("finalize_contenders", **final_contenders_step(run).context).user
    assert "**Methods tried before the list was written" in p and "- method 0: 70%" in p
    off = _bay(**FREE, finalize="contenders")
    _list(off, ["1%", "2%"], group="share")
    assert "Methods tried" not in render("finalize_contenders", **final_contenders_step(off).context).user


def _answered(run, finding="CRISPResso gives Modified 18,759 of 24,344 aligned reads = 77.06%"):
    [tid] = at.apply_tests(run, FreeTestsOut(tests=[{"question": "what share is modified?", "method": "run it",
                                                     "options": ["under 50%", "50% or more"], "measures": "share"}]))
    t = run.state.atests[tid]
    t.status = "picked"
    at.apply_answer(run, t, FreeResultOut(answer="b: 77.06%", rule="b", finding=finding), [])
    t.reliability = 1.0
    return t


def _add_run(**extra):
    run = _bay(**FREE, **EXPLORE, judge_add=True, judge_add_max=2, **extra)
    ids = _list(run, ["10%", "40%", "70%"], group="share")
    return run, ids


def test_the_judge_sees_blanks_and_the_log_and_may_add():
    run, _ = _add_run()
    t = _answered(run)
    step = rule_judge.judge_step(run, [t])
    assert step.schema is RuleJudgeRowFreeAddOut
    p = render("rule_judge", **step.context)
    assert "## Adding a candidate" in p.system and "Add at most 2" in p.system
    assert "**Blanks**" in p.user and "**All tests so far**" in p.user and "77.06%" in p.user
    off = _bay(**FREE)
    _list(off, ["10%", "40%"], group="share")
    t2 = _answered(off)
    step2 = rule_judge.judge_step(off, [t2])
    assert step2.schema is RuleJudgeRowFreeOut
    assert "Adding a candidate" not in render("rule_judge", **step2.context).system


def _judge(run, t, adds, ids):
    out = RuleJudgeRowFreeAddOut(tests=[{"test": t.id, "verdict": "edit", "quote": "aligned reads = 77.06%",
                                         "because": "b", "row": [{"candidate": ids["10%"], "weight": 0.3}]}],
                                 add=adds)
    rule_judge.apply_judge(run, out, [t])


def test_an_added_piece_starts_at_the_judges_chance_and_moves_later():
    run, ids = _add_run()
    t = _answered(run)
    _judge(run, t, [{"group": "share", "value": "77%", "chance": 0.55, "quote": "aligned reads = 77.06%"}], ids)
    [new] = [h for h in run.state.pieces("share") if h.subject == "77%"]
    ch = bayes.chances(run)
    assert ch[new.id] == pytest.approx(0.6)  # snapped to 0.6
    assert ch[ids["70%"]] / ch[ids["10%"]] == pytest.approx(1 / 0.3)  # the others keep their ratios
    t2 = _answered(run, finding="the share is 77.06% again")
    t2.judged_row = {new.id: 0.3}
    assert bayes.chances(run)[new.id] < 0.6


def test_adds_are_checked_and_capped():
    run, ids = _add_run()
    t = _answered(run)
    q = "aligned reads = 77.06%"
    _judge(run, t, [{"group": "share", "value": "70%", "chance": 0.3, "quote": q},            # already listed
                    {"group": "nope", "value": "77%", "chance": 0.3, "quote": q},             # no such group
                    {"group": "share", "value": "78%", "chance": 0.3, "quote": q}], ids)      # past the cap of 2
    assert [h.subject for h in run.state.pieces("share")] == ["10%", "40%", "70%"]
    _judge(run, t, [{"group": "share", "value": "77%", "chance": 0.3, "quote": "words no test printed"}], ids)
    assert len(run.state.pieces("share")) == 3


def test_no_add_without_the_switch():
    run = _bay(**FREE)
    ids = _list(run, ["10%", "40%"], group="share")
    t = _answered(run)
    before = bayes.chances(run)
    _judge(run, t, [{"group": "share", "value": "77%", "chance": 0.6, "quote": "aligned reads = 77.06%"}], ids)
    assert len(run.state.pieces("share")) == 2
    assert all(h.prior_log == 0 for h in run.state.pieces())
    assert set(bayes.chances(run)) == set(before)


@pytest.mark.parametrize("add", [False, True])
async def test_the_loop_runs_offline_with_each_arm(monkeypatch, add):
    import frozen_pipeline as fp  # noqa: PLC0415

    from tests.test_free_tests import FREE as F  # noqa: PLC0415
    from tests.test_free_tests import _free_tests, _requests  # noqa: PLC0415

    monkeypatch.setitem(fp.FORMS, "submit_tests", _free_tests)
    monkeypatch.setitem(fp.FORMS, "submit_test_result", lambda p: {"answer": "a: low", "rule": "a", "finding": "1"})
    real = fp.denoise
    monkeypatch.setattr(fp, "denoise", lambda p: {"findings": [
        f | {"reruns": [r | {"rule": "a"} for r in f["reruns"]]} for f in real(p)["findings"]]})
    params = {**fp.arm_params("62a"), **F, "contender_fixed_list": True, "judge_cap": None, "rounds": 2, **EXPLORE,
              **({"judge_add": True} if add else {})}
    calls = await _requests(params)
    lists = [c for c in calls if "submit_contenders" in c["stage"]]
    assert lists and all("best guesses" in c["text"] for c in lists)
    judges = [c for c in calls if "RuleJudgeRow" in c["stage"]]
    assert judges and all(("Adding a candidate" in c["text"]) == add for c in judges)
