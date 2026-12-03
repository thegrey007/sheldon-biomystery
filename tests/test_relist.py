"""The list revision after round N (`contender_relist`)."""

from __future__ import annotations

from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import ContendersOut
from tests.test_bayes import _bay, _four, _test
from tests.test_cl2_v5 import ROW, V5


def _tested(run):
    ids, _ = _four(run)
    _test(run, [{"when": "yes", "rule_out": [ids["A"]]}, {"when": "no", "rule_out": [ids["tomato"]]}])
    return ids


def test_relist_reopens_every_group_only_at_the_round_after_n():
    run = _bay(contender_relist=1, **V5)
    _tested(run)
    run.round = 1
    assert ct.needed(run)[0] == []
    run.round = 2
    assert ct.needed(run)[0] == list(run.state.groups)
    run.round = 3
    assert ct.needed(run)[0] == []


def test_relist_is_off_by_default_and_needs_a_test_run():
    run = _bay(**V5)
    _tested(run)
    run.round = 2
    assert ct.needed(run)[0] == []
    fresh = _bay(contender_relist=1, **V5)
    _four(fresh)
    fresh.round = 2
    assert ct.needed(fresh)[0] == []


def test_relist_shows_the_tests_and_caps_the_new_pieces_once():
    run = _bay(contender_relist=1, relist_k=2, **V5)
    _tested(run)
    run.round = 2
    step = ct.contenders_step(run, later=True)
    user = render("contenders", **step.context).user
    assert "written before any test ran" in user and "at most 2 in all" in user
    g = next(iter(run.state.groups))
    many = ContendersOut(pieces=[{"group": g, "statement": f"It is {v}", "value": v} for v in ("p", "q", "r")])
    need = step.require
    sent_back = need(many)
    assert sent_back and "at most 2" in sent_back
    assert need(many) is None
    before = len(run.state.pieces(g))
    ct.apply_contenders(run, many)
    assert len(run.state.pieces(g)) == before + 3


def test_a_late_piece_starts_at_the_median_of_the_tested_pieces():
    from sheldon.methods.sheldon import bayes

    run = _bay(contender_relist=1, row_uncovered="median", **ROW)
    ids = _tested(run)
    run.round = 2
    g = next(iter(run.state.groups))
    ct.apply_contenders(run, ContendersOut(pieces=[{"group": g, "statement": "It is new", "value": "new"}]))
    new = next(h.id for h in run.state.pieces(g) if h.subject == "new")
    ch = bayes.chances(run)
    assert ch[ids["A"]] < ch[new] < max(ch.values()) + 1e-12
