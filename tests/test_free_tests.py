"""`free_tests` (multiple-choice tests, all run, the judge writes the row) and `contender_fixed_list` (config 75)."""

from __future__ import annotations

from types import SimpleNamespace

import frozen_pipeline as fp
import pytest

from sheldon import smoke
from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes, denoise, rule_judge
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import (
    ContendersOut,
    FreeResultOut,
    FreeTestsOut,
    RuleJudgeRowFreeOut,
)
from tests.test_bayes import _bay
from tests.test_contenders import _list

FREE = dict(free_tests=True, bayes_score="row", rule_judge="row", judge_values=[1, 0.7, 0.3], n_tests=5,
            contender_k=5)


def _free_run(**extra):
    run = _bay(**(FREE | extra))
    ids = _list(run, ["tomato", "C", "A", "B"], group="fruit")
    return run, ids


def _write(run, *tests):
    return [run.state.atests[t] for t in at.apply_tests(run, FreeTestsOut(tests=list(tests)))]


def _q(q, options=("low", "high"), measures=""):
    return {"question": q, "method": f"look at {q}", "options": list(options), "measures": measures}


def test_options_become_lettered_rules_and_none():
    rules = at.option_rules(["low", " high  share ", ""])
    assert [(r["id"], r["when"]) for r in rules] == [("a", "low"), ("b", "high share"), ("none", "none of the above")]
    assert all(not r["rule_out"] and not r["weaken"] for r in rules)


def test_the_writer_is_asked_for_options_and_sent_back_once_per_problem():
    run, _ = _free_run()
    step = at.tests_step(run)
    assert step.schema is FreeTestsOut
    system = render("tests", **step.context).system
    assert "Two to six short answer options" in system and "All of them run this round" in system
    assert "rule_out" not in system
    assert "fewer than two options" in step.require(FreeTestsOut(tests=[_q("one?", options=["x"])]))
    same = FreeTestsOut(tests=[_q("same?"), _q("Same?")])
    assert "same question" in step.require(same)
    assert step.require(FreeTestsOut(tests=[_q("one?"), _q("two?")])) is None
    off = _bay()
    _list(off, ["tomato", "C"], group="fruit")
    assert "Two to six short answer options" not in render("tests", **at.tests_step(off).context).system


def test_every_written_test_runs():
    run, _ = _free_run()
    made = _write(run, *[_q(f"question {i}?") for i in range(5)])
    chosen = at.pick(run, 5)
    assert [t.id for t in chosen] == [t.id for t in made] and all(t.status == "picked" for t in chosen)


def test_the_runner_sees_lettered_options_and_its_letter_fires():
    run, _ = _free_run()
    [t] = _write(run, _q("which share?", options=["under half", "over half"]))
    step = at.run_step(run, t)
    assert step.schema is FreeResultOut
    p = render("test_run", **step.context)
    assert "- a: under half\n- b: over half\n- none: none of the above" in p.user
    assert "letter of the option" in p.system and "printed it" not in p.system
    for said, want in (("B) over half", "b"), ("option a", "a"), ("None of the above", "none")):
        t.status = "picked"
        at.apply_answer(run, t, FreeResultOut(answer="it is so", rule=said, finding="printed"), [])
        assert t.fired == want and t.status == "done"


def _checked(run, t, letters, printed=""):
    out = denoise.DenoiseBayesOut(findings=[{"observation": t.observation, "tier": "fragile", "statement": "held",
                                             "weak_point": {"check": "c", "result": "r"},
                                             "reruns": [{"variant": f"v{i}", "value": "fits", "rule": x}
                                                        for i, x in enumerate(letters)]}])
    retr = [SimpleNamespace(id="r9", result=SimpleNamespace(render=lambda limit=0: f"output {printed}"))]
    denoise.apply_check(run, out, retr)
    return t.reliability


def test_reruns_count_by_letter_and_fragile_still_counts():
    run, _ = _free_run()
    [t] = _write(run, _q("which?", options=["x", "y"]))
    t.status = "picked"
    at.apply_answer(run, t, FreeResultOut(answer="x", rule="a", finding="saw x"), [])
    r = _checked(run, t, ["a"] * 9 + ["b"])
    assert t.agree == 9 and r == pytest.approx(bayes.reliability_of(0.9, 3))
    step = denoise.check_step(run, [run.state.observations[t.observation]])
    assert "each rerun's `rule` is the letter" in render("denoise", **step.context).user


def test_the_judge_writes_the_row_from_all_ones():
    run, ids = _free_run()
    [t] = _write(run, _q("which?", options=["x", "y"]))
    t.status = "picked"
    at.apply_answer(run, t, FreeResultOut(answer="x: the community is of the x kind", rule="a", finding="saw x"), [])
    t.reliability = 1.0
    step = rule_judge.judge_step(run, [t])
    assert step.schema is RuleJudgeRowFreeOut
    p = render("rule_judge", **step.context)
    assert "asked as a multiple choice" in p.system and "0.3: the result would surprise you" in p.system
    assert "- Options: a: x; b: y; none: none of the above" in p.user and "Row for this answer" not in p.user
    out = RuleJudgeRowFreeOut(tests=[{"test": t.id, "verdict": "edit", "quote": "the community is of the x kind",
                                      "because": "b", "row": [{"candidate": ids["A"], "weight": 0.3},
                                                               {"candidate": ids["B"], "weight": 0.65}]}])
    rule_judge.apply_judge(run, out, [t])
    assert t.judged_row[ids["A"]] == 0.3 and t.judged_row[ids["B"]] == 0.7 and t.judged_row[ids["C"]] == 1.0
    ch = bayes.chances(run)
    assert ch[ids["tomato"]] / ch[ids["A"]] == pytest.approx(1 / 0.3)


def test_fixed_list_sends_back_a_range_and_never_narrows():
    run = _bay(contender_fixed_list=True)
    step = ct.contenders_step(run)
    assert "This list is final" in render("contenders", **step.context).system
    form = ContendersOut(groups=[{"name": "n", "answers": "the count"}],
                         pieces=[{"group": "n", "value": "10-19", "form": "range"}] +
                                [{"group": "n", "value": str(i)} for i in range(8)])
    assert "is a range or a set" in step.require(form)
    assert "is a range or a set" not in (step.require(form) or "")
    ct.apply_contenders(run, form)
    assert ct.needed(run) == ([], [])
    off = _bay()
    assert "This list is final" not in render("contenders", **ct.contenders_step(off).context).system
    ct.apply_contenders(off, form)
    assert ct.needed(off)[1]


async def _requests(params):
    from sheldon.core import llm as llm_mod  # noqa: PLC0415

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


def _free_tests(prompt):
    done = len(fp.ids(r"\[(t\d+)\]", fp.section(prompt, "**Tests already run**")))
    return {"tests": [{"question": f"Is the {fp.WORDS[(done + i) % len(fp.WORDS)]} share low or high?",
                       "method": "count it", "options": ["low", "high"], "measures": f"share {done + i}"}
                      for i in range(5)]}


async def test_the_loop_runs_offline_with_both_switches(monkeypatch):
    monkeypatch.setitem(fp.FORMS, "submit_tests", _free_tests)
    monkeypatch.setitem(fp.FORMS, "submit_test_result", lambda p: {"answer": "a: low", "rule": "a", "finding": "1"})
    real = fp.denoise
    monkeypatch.setattr(fp, "denoise", lambda p: {"findings": [
        f | {"reruns": [r | {"rule": "a"} for r in f["reruns"]]} for f in real(p)["findings"]]})
    base = fp.arm_params("62a")
    calls = await _requests({**base, **FREE, "contender_fixed_list": True, "judge_cap": None, "rounds": 3})
    writers = [c for c in calls if "submit_tests" in c["stage"]]
    assert writers and all("Two to six short answer options" in c["text"] for c in writers)
    lists = [c for c in calls if "submit_contenders" in c["stage"]]
    assert len(lists) == 3 and all("This list is final" in c["text"] for c in lists)  # round 1 of each task only
    runners = [c for c in calls if "submit_test_result" in c["stage"]]
    assert runners and all("letter of the option" in c["text"] for c in runners)
    assert any("asked as a multiple choice" in c["text"] for c in calls)
