"""`contender_soft` (robust results move log weights; a piece far under its group's leader is dormant and comes
back when the gap closes) and `atest_repeat_entities` (templated tests over different entities are not repeats)."""

from __future__ import annotations

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.state import SHELVED
from tests.test_atomic_tests import _answer, _at, _draft, _pool, _write


def _fire(run, i, rules, rule="r1"):
    [t] = _write(run, _draft(f"q{i}?", rules, method=f"m{i}"))
    _answer(run, t, "a", rule)
    return ct.whittle(run)


def test_one_rule_out_does_not_remove_a_piece():
    run = _at(contender_soft=True)
    p, none = _pool(run, 3)
    assert _fire(run, 0, [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "rule_out": [p[1]]}]) == []
    h = run.state.hypotheses[p[0]]
    assert h.status != SHELVED and round(h.log_weight, 3) == -1.386
    assert run.state.hypotheses[p[1]].log_weight == 0.0


def test_two_results_against_a_piece_make_it_dormant_and_the_leader_never_goes():
    run = _at(contender_soft=True)
    p, none = _pool(run, 3)
    rules = [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "rule_out": [p[1]]}]
    _fire(run, 0, rules)
    assert _fire(run, 1, rules) == [p[0]]
    h = run.state.hypotheses[p[0]]
    assert h.status == SHELVED and h.rejected and h.id not in {x.id for x in ct._live(run, "sig")}
    for i in range(2, 8):
        _fire(run, i, [{"when": "a", "rule_out": [x for x in p if x != p[1]] + [none]}, {"when": "b"}])
    assert [x.id for x in ct._live(run, "sig")] == [p[1]]


def test_a_dormant_piece_comes_back_when_the_leader_falls():
    run = _at(contender_soft=True)
    p, none = _pool(run, 3)
    rules = [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "rule_out": [p[1]]}]
    _fire(run, 0, rules)
    _fire(run, 1, rules)
    assert run.state.hypotheses[p[0]].status == SHELVED
    for i in range(2, 4):
        _fire(run, i, [{"when": "a", "rule_out": [p[1], p[2], none]}, {"when": "b"}])
    h = run.state.hypotheses[p[0]]
    assert h.status != SHELVED and not h.rejected
    assert any(k == "contenders.dormant" and v.get("revived") == [p[0]] for k, v in run.events)


def test_off_keeps_the_hard_removal():
    run = _at()
    p, none = _pool(run, 3)
    assert _fire(run, 0, [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "rule_out": [p[1]]}]) == [p[0]]


def test_templated_tests_over_different_entities_are_not_repeats():
    on, off = _at(atest_repeat_entities=True), _at()
    for run in (on, off):
        p, none = _pool(run, 3)
        rules = [{"when": "up", "rule_out": [p[0]]}, {"when": "down", "rule_out": [p[1]]}]
        [a] = _write(run, _draft("direction of Class_A in the Heart sheet", rules, method="compare Class_A"))
        [b] = _write(run, _draft("direction of Class_B in the Heart sheet", rules, method="compare Class_B"))
        [c] = _write(run, _draft("the direction of Class_A in the Heart sheet", rules, method="compare Class_A"))
        a.status = "done"
        run.pair = (b, c)
    b, c = on.pair
    assert not at._repeat(on, b, on.state.atests["t1"]) and at._repeat(on, c, on.state.atests["t1"])
    b, c = off.pair
    assert at._repeat(off, b, off.state.atests["t1"])
