"""Measured tests: prediction logic, code verdicts, scores, and the decision they hand to finalize."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

import pytest

from sheldon.core.types import Task, Usage
from sheldon.methods.sheldon import measured_tests as mt
from sheldon.methods.sheldon import stages
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.run import Run
from sheldon.methods.sheldon.state import State


def p(op, value, high="", key="k"):
    return {"key": key, "op": op, "value": value, "high": high}


def test_holds_compares_numbers_labels_and_lists():
    assert mt.holds(p("<", "-1"), -1.8) is True
    assert mt.holds(p(">=", "0.5"), "0.4") is False
    assert mt.holds(p("between", "2", "1"), 1.5) is True
    assert mt.holds(p("==", "TP53"), " tp53. ") is True
    assert mt.holds(p("!=", "TP53"), "BRCA1") is True
    assert mt.holds(p("in", "liver, kidney"), "Kidney") is True
    assert mt.holds(p("==", "Sample_1, Sample_3"), ["sample_3", "Sample_1"]) is True
    assert mt.holds(p("<", "1"), "not a number") is None
    assert mt.holds(p("<", "1"), None) is None


def test_conflict_needs_values_that_cannot_both_hold():
    assert mt.conflict(p("<", "-1"), p(">", "-0.3"))
    assert not mt.conflict(p("<", "-1"), p("<", "-0.5"))
    assert mt.conflict(p("<", "1"), p(">=", "1"))
    assert not mt.conflict(p("<=", "1"), p(">=", "1"))
    assert mt.conflict(p("between", "0", "1"), p("between", "2", "3"))
    assert mt.conflict(p("==", "TP53"), p("==", "BRCA1"))
    assert not mt.conflict(p("in", "TP53, BRCA1"), p("==", "brca1"))
    assert mt.conflict(p("==", "TP53"), p("!=", "TP53"))
    assert not mt.conflict(p("!=", "TP53"), p("!=", "BRCA1"))
    assert mt.conflict(p("==", "S1, S2"), p("==", "S1, S3"))


def test_separating_keys_are_those_two_hypotheses_disagree_on():
    preds = {"h1": [p("<", "-1", key="fc"), p(">", "5", key="depth")],
             "h2": [p(">", "-0.3", key="fc"), p(">", "4", key="depth")]}
    assert mt.separating(["fc", "depth"], preds) == ["fc"]
    assert mt.separating(["depth"], preds) == []


def test_deciding_keys_are_those_the_value_did_not_treat_alike():
    preds = {"h1": [p("between", "0.4", "1", key="a"), p("between", "0.4", "1", key="b"), p("<", "1", key="d")],
             "h2": [p(">=", "0.9", key="a"), p("between", "0.5", "0.95", key="b"), p("==", "S13", key="c"),
                    p("<", "2", key="d")],
             "h3": [p(">=", "0.9", key="a"), p("<", "0.6", key="b"), p("==", "S13", key="c"), p("<", "3", key="d")],
             "h4": []}
    outcome = {"h1": {"a": True, "b": True, "d": False}, "h2": {"a": True, "b": False, "c": False, "d": False},
               "h3": {"a": True, "b": False, "c": False, "d": None}}
    assert mt.deciding(preds, outcome) == ["b", "c"]


def test_a_held_prediction_counts_only_where_it_excluded_a_competitor():
    preds = {"vague": [p("between", "0.05", "1", key="a"), p("==", "S5", key="c")],
             "bold": [p("<", "0.3", key="a"), p("==", "S13", key="c")],
             "other": [p("between", "0.5", "0.95", key="a")]}
    outcome = {"vague": {"a": True, "c": True}, "bold": {"a": False, "c": False}, "other": {"a": True}}
    assert mt.scored(preds, outcome) == {"vague": {"c": True}, "bold": {"a": False, "c": False},
                                         "other": {"a": True}}


def test_control_is_recovered_within_a_quarter_or_by_equal_label():
    assert mt.control_recovered({"planted": -0.74, "recovered": -0.6})
    assert not mt.control_recovered({"planted": -0.74, "recovered": -0.2})
    assert mt.control_recovered({"planted": "GENE7", "recovered": "gene7"})
    assert not mt.control_recovered({"planted": 1})
    assert not mt.control_recovered(None)


def state_with_test(counted=True):
    s = State()
    h1 = s.add("TP53 was knocked out", "", "", 1)
    h2 = s.add("BRCA1 was knocked out", "", "", 1)
    s.tested(h1, 1)
    s.tested(h2, 1)
    s.measured.append({"round": 1, "keys": [{"name": "fc", "definition": "log2 fold change of TP53", "kind": "number"}],
                       "predictions": {h1.id: [p("<", "-1", key="fc")], h2.id: [p(">", "-0.3", key="fc")]},
                       "separating": ["fc"], "deciding": ["fc"], "values": {"fc": -2.1},
                       "scored": {h1.id: {"fc": True}, h2.id: {"fc": False}},
                       "outcome": {h1.id: {"fc": True}, h2.id: {"fc": False}}, "counted": counted})
    return s, h1, h2


def test_scores_leaders_ranking_and_snapshot():
    s, h1, h2 = state_with_test()
    assert s.measured_counts(h1.id) == (1, 0) and s.measured_counts(h2.id) == (0, 1)
    assert s.measured_score(h1.id) > 0.5 > s.measured_score(h2.id)
    assert [h.id for h in s.measured_leaders()] == [h1.id]
    assert s.ranked()[0].id == h1.id
    assert "held" in s.render_measured() and "did not hold" in s.render_measured()
    again = State.restore(json.loads(json.dumps(s.snapshot())))
    assert again.measured_score(h1.id) == s.measured_score(h1.id)


def test_a_test_that_does_not_count_decides_nothing():
    s, h1, h2 = state_with_test(counted=False)
    assert s.measured_score(h1.id) == s.measured_score(h2.id) == 0.5
    assert s.measured_leaders() == []


class Trace:
    def __init__(self):
        self.events = []

    def log(self, kind, **kw):
        self.events.append((kind, kw))


def make_run(tmp_path, **params):
    ctx = SimpleNamespace(benchmark=SimpleNamespace(), tools=None, trace=Trace(),
                          get_engine=lambda: SimpleNamespace(brings_own_tools=False))
    task = Task(id="t", benchmark="b", question="Which gene was knocked out?", answer=None)
    run = Run(ctx=ctx, task=task, param=lambda name, default=None: params.get(name, default))
    run.workspace = lambda: str(tmp_path)
    run.round = 1
    h1 = run.state.add("TP53 was knocked out", "", "", 1)
    h2 = run.state.add("BRCA1 was knocked out", "", "", 1)
    run.state.tested(h1, 1)
    run.state.tested(h2, 1)
    return run, h1, h2


def fake_staged(tmp_path, designs, predictions, values, control=None):
    calls = []

    async def staged(run, step, tools=None):
        calls.append(step.tag)
        if step.tag == "test_design":
            assert step.allow_search is False
            keys = designs.pop(0)
            out = mt.DesignOut(keys=[mt.KeyDraft(name=n, definition=f"definition of {n}") for n in keys])
        elif step.tag.startswith("test_predict."):
            assert step.allow_search is False and "BRCA1" not in step.context["hypothesis"] or "TP53" not in \
                step.context["hypothesis"]
            out = mt.PredictOut(predictions=[mt.PredictionDraft(**x) for x in predictions[step.tag.split(".")[1]]])
        else:
            assert step.tag == "test_measure" and "BRCA1" not in step.context["observations"]
            (tmp_path / step.context["values_file"]).write_text(json.dumps(values), encoding="utf-8")
            if control is not None and step.context["control_file"]:
                (tmp_path / step.context["control_dir"]).mkdir()
                (tmp_path / step.context["control_dir"] / "copy.tsv").write_text("planted", encoding="utf-8")
                (tmp_path / step.context["control_file"]).write_text(json.dumps(control), encoding="utf-8")
            out = mt.MeasureOut(script_path="m.py")
        return SimpleNamespace(parsed=out, usage=Usage(calls=1), retrievals=[])
    return staged, calls


def test_run_test_files_code_verdicts(monkeypatch, tmp_path):
    run, h1, h2 = make_run(tmp_path)
    staged, calls = fake_staged(tmp_path, [["fc"]], {
        h1.id: [{"key": "fc", "op": "<", "value": "-1"}], h2.id: [{"key": "fc", "op": ">", "value": "-0.3"}]},
        {"fc": -2.1})
    monkeypatch.setattr(mt, "staged", staged)
    usage, filed = asyncio.run(mt.run_test(run))
    assert filed and usage.calls == 4 and calls[0] == "test_design" and calls[-1] == "test_measure"
    o = next(o for o in run.state.observations.values() if o.origin == "measured_test")
    assert o.verdicts[h1.id]["relation"] == "supports" and o.verdicts[h2.id]["relation"] == "refutes"
    assert [h.id for h in run.state.measured_leaders()] == [h1.id]


def test_run_test_asks_again_when_no_key_separates_then_falls_back(monkeypatch, tmp_path):
    run, h1, h2 = make_run(tmp_path)
    same = {h1.id: [{"key": "depth", "op": ">", "value": "5"}], h2.id: [{"key": "depth", "op": ">", "value": "4"}]}
    staged, calls = fake_staged(tmp_path, [["depth"], ["depth"]], same, {"depth": 9})
    monkeypatch.setattr(mt, "staged", staged)
    _usage, filed = asyncio.run(mt.run_test(run))
    assert not filed and calls.count("test_design") == 2 and "test_measure" not in calls
    assert ("measured.skipped", {"round": 1, "reason": "no key separates the hypotheses"}) in run.ctx.trace.events


def test_a_control_that_is_not_recovered_makes_verdicts_neutral(monkeypatch, tmp_path):
    run, h1, h2 = make_run(tmp_path, measured_control=True)
    staged, _calls = fake_staged(tmp_path, [["fc"]], {
        h1.id: [{"key": "fc", "op": "<", "value": "-1"}], h2.id: [{"key": "fc", "op": ">", "value": "-0.3"}]},
        {"fc": -2.1}, control={"key": "fc", "planted": -0.74, "recovered": 0.1})
    monkeypatch.setattr(mt, "staged", staged)
    _usage, filed = asyncio.run(mt.run_test(run))
    assert not filed and run.state.measured[-1]["why_not_counted"] == "the positive control was not recovered"
    assert run.state.measured[-1]["control"]["planted"] == -0.74
    assert not (tmp_path / "measured_r1" / "control.json").exists()
    assert (tmp_path / "measured_r1" / "values.json").exists()
    o = next(o for o in run.state.observations.values() if o.origin == "measured_test")
    assert {v["relation"] for v in o.verdicts.values()} == {"neutral"}


def test_harness_decision_and_exploit_keep_the_measured_leader(tmp_path):
    run, h1, h2 = make_run(tmp_path, measured_tests="replace", measured_final="harness")
    run.state.measured.append({"round": 1, "keys": [{"name": "fc", "definition": "d", "kind": "number"}],
                               "predictions": {h1.id: [p("<", "-1", key="fc")], h2.id: [p(">", "-0.3", key="fc")]},
                               "separating": ["fc"], "deciding": ["fc"], "values": {"fc": -2.1},
                               "scored": {h1.id: {"fc": True}, h2.id: {"fc": False}},
                               "outcome": {h1.id: {"fc": True}, h2.id: {"fc": False}}, "counted": True})
    text, listed = stages.measured_decision(run)
    assert listed == [h1.id] and f"1. [{h1.id}]" in text and "names a complete answer" in text
    out = SimpleNamespace(ops=[SimpleNamespace(hypothesis=h1.id, op="shelve", statement="", rationale="weak"),
                               SimpleNamespace(hypothesis=h2.id, op="shelve", statement="", rationale="refuted")])
    done = stages.apply_exploit(run, out)
    assert h1.id in done["keep"] and h2.id in done["shelve"]


def counted_test(round_i, predictions, scored):
    return {"round": round_i, "keys": [], "predictions": predictions, "separating": [], "deciding": [],
            "values": {}, "scored": scored, "outcome": {}, "counted": True}


def test_defenders_of_the_measured_order_join_each_test_even_when_shelved(tmp_path):
    run, h1, h2 = make_run(tmp_path, measured_defenders=2)
    run.state.measured.append(counted_test(1, {h1.id: [p("<", "-1", key="fc")], h2.id: [p(">", "0", key="fc")]},
                                           {h1.id: {"fc": True}, h2.id: {"fc": False}}))
    run.state.shelve(h1, "weak", 1)
    run.round = 2
    h3 = run.state.add("MYC was knocked out", "", "", 2)
    run.state.tested(h3, 2)
    assert [h.id for h in mt._hypotheses(run)] == [h1.id, h3.id, h2.id]
    run.param = lambda name, default=None: default
    assert [h.id for h in mt._hypotheses(run)] == [h3.id, h2.id]


def test_with_defenders_the_decision_ranks_only_the_hypotheses_of_the_last_counted_test(tmp_path):
    run, h1, h2 = make_run(tmp_path, measured_tests="replace", measured_final="harness", measured_defenders=2)
    h3 = run.state.add("MYC was knocked out", "", "", 2)
    run.state.measured.append(counted_test(1, {h1.id: [p("<", "-1", key="a"), p("<", "-1", key="b")],
                                               h2.id: [p(">", "0", key="a")]},
                                           {h1.id: {"a": True, "b": True}, h2.id: {"a": False}}))
    run.state.measured.append(counted_test(2, {h2.id: [p(">", "0", key="c")], h3.id: [p("<", "0", key="c")]},
                                           {h2.id: {"c": False}, h3.id: {"c": True}}))
    assert [h.id for h in run.state.measured_order()] == [h1.id, h3.id]
    text, listed = stages.measured_decision(run)
    assert listed == [h3.id] and f"[{h1.id}]" not in text


def test_harness_claims_lists_the_same_order_and_lets_other_parts_come_from_the_investigation(tmp_path):
    def decision(final):
        run, h1, h2 = make_run(tmp_path, measured_tests="replace", measured_final=final)
        run.state.measured.append(counted_test(1, {h1.id: [p("<", "-1", key="fc")], h2.id: [p(">", "0", key="fc")]},
                                               {h1.id: {"fc": True}, h2.id: {"fc": False}}))
        return stages.measured_decision(run), h1

    (claims, listed), h1 = decision("harness_claims")
    (whole, listed_whole), _ = decision("harness")
    assert listed == listed_whole == [h1.id]
    assert "the one higher in the list wins" in claims and "names a complete answer" not in claims
    assert "names a complete answer" in whole
    assert decision("advice")[0] == ("", [])


def test_prompts_render():
    base = dict(situation="Which gene?", tools=False, executable="", seed="")
    assert "exclude each other" in render("test_design", **base, hypotheses="h1 TP53", observations="(none)",
                                          measured="", feedback="").system
    assert "Assume that the hypothesis is true" in render("test_predict", **base, hypothesis="TP53",
                                                          keys="- `fc`").system
    measure = render("test_measure", **base, keys="- `fc`", observations="(none)", folder="m1",
                     values_file="m1/v.json", control_file="m1/c.json", control_dir="m1/copies")
    assert "m1/v.json" in measure.system and "m1/c.json" in measure.system and "m1/copies" in measure.system
    assert "in the units of the key" in measure.system
    final = render("finalize", **base, question="Which gene?", answer_hint="A gene symbol.", requirements=[],
                   hypotheses="h1", observations="(none)", retrievals="", measured="- test",
                   required_answer="The measured tests decide the answer: [h1] TP53")
    assert "Decision of the measured tests" in final.user


def test_measured_final_off_from_yaml_shows_no_measured_section_and_unknown_values_stop(tmp_path):
    def final_context(final):
        run, h1, h2 = make_run(tmp_path, measured_tests="replace", measured_final=final)
        run.situation = lambda: "Which gene was knocked out?"
        run.deliverable = lambda: ""
        run.requirements = lambda: []
        run.record = lambda: []
        run.base_context = lambda: {}
        run.state.measured.append(counted_test(1, {h1.id: [p("<", "-1", key="fc")], h2.id: [p(">", "0", key="fc")]},
                                               {h1.id: {"fc": True}, h2.id: {"fc": False}}))
        return stages.final_step(run).context

    for off in (False, None, "off"):
        ctx = final_context(off)
        assert ctx["measured"] == "" and ctx["required_answer"] == ""
    advice = final_context("advice")
    assert advice["measured"] and advice["required_answer"] == ""
    assert final_context("harness")["required_answer"]
    with pytest.raises(ValueError, match="unknown measured_final"):
        final_context("maybe")
