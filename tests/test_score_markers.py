"""Feature score tests (`score_markers`) and the standard-tool reading (`standard_reading`)."""

from __future__ import annotations

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import AtomicTestsMarkedOut, AtomicTestsScoredOut
from tests.test_bayes import _bay
from tests.test_cl2_v5 import V5
from tests.test_contenders import _list


def _form(ids, feats, group="fruit"):
    return AtomicTestsMarkedOut(tests=[{
        "question": "share of each piece's features shown?", "method": "look up each feature in the table",
        "measures": "feature share", "scores_group": group, "better": "higher",
        "markers": [{"piece": ids[k], "features": v} for k, v in feats.items()]}])


def test_markers_are_kept_per_live_piece_and_shown_to_the_runner():
    run = _bay(score_markers=True, **V5)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    feats = {"a": ["x1", "x2", "x3"], "b": ["y1", "y2", "y3"], "c": ["z1", "z2", "z3", "z3"]}
    [tid] = at.apply_tests(run, _form(ids, feats))
    t = run.state.atests[tid]
    assert t.markers == {ids["a"]: ["x1", "x2", "x3"], ids["b"]: ["y1", "y2", "y3"], ids["c"]: ["z1", "z2", "z3"]}
    t.status = "picked"
    step = at.run_step(run, t)
    text = render("test_run", **step.context).system + render("test_run", **step.context).user
    assert "features: x1; x2; x3" in text and "share of its listed features" in text


def test_a_piece_with_too_few_features_or_uneven_lists_is_sent_back():
    run = _bay(score_markers=True, **V5)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    need = at._need_tests(run)
    short = need(_form(ids, {"a": ["x1", "x2", "x3"], "b": ["y1"], "c": ["z1", "z2", "z3"]}))
    assert short and ids["b"] in short and "fewer than 3" in short
    uneven = need(_form(ids, {"a": ["x1", "x2", "x3"], "b": ["y1", "y2", "y3"], "c": [f"z{i}" for i in range(7)]}))
    assert uneven and "same number" in uneven


def test_markers_are_off_by_default():
    run = _bay(**V5)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    [tid] = at.apply_tests(run, _form(ids, {k: ["f1", "f2", "f3"] for k in "abc"}))
    assert run.state.atests[tid].markers == {}
    step = at.tests_step(run)
    assert step.schema is AtomicTestsScoredOut
    assert "feature score test" not in render("tests", **step.context).system


def test_the_writer_is_told_about_feature_score_tests_when_on():
    run = _bay(score_markers=True, **V5)
    _list(run, ["a", "b", "c"], group="fruit")
    step = at.tests_step(run)
    assert step.schema is AtomicTestsMarkedOut
    assert "feature score test" in render("tests", **step.context).system


def test_snapshot_keeps_the_markers():
    from sheldon.methods.sheldon.state import State

    run = _bay(score_markers=True, **V5)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    [tid] = at.apply_tests(run, _form(ids, {k: ["f1", "f2", "f3"] for k in "abc"}))
    back = State.restore(run.state.snapshot())
    assert back.atests[tid].markers == run.state.atests[tid].markers


def test_the_standard_tool_reading_is_asked_only_when_on():
    base = dict(situation="s", readings=True, many=False, sets=False, kinds=0, first_solve="", later=False)
    assert "established, published tool" in render("contenders", standard_reading=True, **base).system
    assert "established, published tool" not in render("contenders", standard_reading=False, **base).system
