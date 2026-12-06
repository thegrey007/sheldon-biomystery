"""`contrast_tied_leaders`: from round 2, two leading pieces whose chances are within `tie_ratio` are named to the
writer, a form with no test that sets them apart is sent back once, and the picker runs the best such test first."""

from __future__ import annotations

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes
from sheldon.methods.sheldon.prompts import render
from tests.test_atomic_tests import _draft, _form, _write
from tests.test_bayes import _bay
from tests.test_contenders import _list


def _chances(run, monkeypatch, by_subject):
    ch = {h.id: by_subject.get(h.subject, 0.05) for h in run.state.hypotheses.values()}
    monkeypatch.setattr(bayes, "chances", lambda run: ch)


def _setup(monkeypatch, **extra):
    run = _bay(contrast_tied_leaders=True, **extra)
    ids = _list(run, ["A", "B", "C", "D"], group="gene")
    run.round = 2
    _chances(run, monkeypatch, {"A": 0.4, "B": 0.35, "C": 0.15, "D": 0.1})
    return run, ids


def test_tied_leaders_are_found_from_round_two_only_and_only_with_the_switch(monkeypatch):
    run, ids = _setup(monkeypatch)
    assert at.tied_leaders(run) == [("gene", ids["A"], ids["B"])]
    run.round = 1
    assert at.tied_leaders(run) == []
    off = _bay()
    _list(off, ["A", "B"], group="gene")
    off.round = 2
    assert at.tied_leaders(off) == []


def test_a_clear_leader_is_not_a_tie(monkeypatch):
    run, _ = _setup(monkeypatch)
    _chances(run, monkeypatch, {"A": 0.6, "B": 0.2, "C": 0.1, "D": 0.1})
    assert at.tied_leaders(run) == []


def test_the_writer_is_told_the_tied_pair_with_score_tests_off(monkeypatch):
    run, ids = _setup(monkeypatch)
    rendered = render("tests", **at.tests_step(run).context)
    text = rendered.system + rendered.user
    assert f"[{ids['A']}] A and [{ids['B']}] B" in text
    assert "rules out the second" in text


def test_splits_needs_an_outcome_against_each_piece():
    assert at.splits([(["b"], []), (["a"], []), ([], [])], "a", "b")
    assert at.splits([([], ["b"]), (["a"], [])], "a", "b")
    assert not at.splits([(["b"], []), ([], [])], "a", "b")
    assert not at.splits([(["a", "b"], []), ([], [])], "a", "b")


def test_a_form_with_no_test_that_sets_the_pair_apart_is_sent_back_once(monkeypatch):
    run, ids = _setup(monkeypatch)
    need = at._need_tests(run)
    weak = _draft("is C high?", [{"when": "yes", "rule_out": [ids["C"]]}, {"when": "no", "rule_out": [ids["D"]]}])
    form = _form(weak, _draft("q2", [{"when": "x", "rule_out": [ids["A"], ids["C"]]}, {"when": "y", "rule_out": [ids["D"]]}]),
                 _draft("q3", [{"when": "x", "weaken": [ids["B"]]}, {"when": "y", "weaken": [ids["C"]]}]))
    problem = need(form)
    assert problem and "sets apart" in problem and ids["A"] in problem
    assert "sets apart" not in (need(form) or "")


def test_a_splitting_test_satisfies_the_check(monkeypatch):
    run, ids = _setup(monkeypatch)
    duel = _draft("which is higher?", [{"when": "first", "rule_out": [ids["B"]]},
                                       {"when": "second", "rule_out": [ids["A"]]},
                                       {"when": "other", "weaken": [ids["C"], ids["D"]]}])
    assert "sets apart" not in (at._need_tests(run)(_form(duel)) or "")


def test_the_picker_runs_the_splitting_test_before_a_higher_gain_test(monkeypatch):
    run, ids = _setup(monkeypatch, contender_k=1)
    wide, duel = _write(run,
                        _draft("is it C or D?", [{"when": "yes", "rule_out": [ids["A"], ids["B"]]},
                                                 {"when": "no", "rule_out": [ids["C"], ids["D"]]}]),
                        _draft("A or B?", [{"when": "first", "rule_out": [ids["B"]]},
                                           {"when": "second", "rule_out": [ids["A"]]},
                                           {"when": "other", "rule_out": [ids["C"]]}]))
    monkeypatch.setattr(bayes, "info_gain", lambda run, t, sh, r: 1.0 if t.id == wide.id else 0.1)
    assert [t.id for t in at.pick(run, 1)] == [duel.id]


def test_without_ties_the_picker_is_unchanged(monkeypatch):
    run, ids = _setup(monkeypatch, contender_k=1)
    _chances(run, monkeypatch, {"A": 0.7, "B": 0.1, "C": 0.1, "D": 0.1})
    wide, duel = _write(run,
                        _draft("is it C or D?", [{"when": "yes", "rule_out": [ids["A"], ids["B"]]},
                                                 {"when": "no", "rule_out": [ids["C"], ids["D"]]}]),
                        _draft("A or B?", [{"when": "first", "rule_out": [ids["B"]]},
                                           {"when": "second", "rule_out": [ids["A"]]},
                                           {"when": "other", "rule_out": [ids["C"]]}]))
    monkeypatch.setattr(bayes, "info_gain", lambda run, t, sh, r: 1.0 if t.id == wide.id else 0.1)
    assert [t.id for t in at.pick(run, 1)] == [wide.id]
