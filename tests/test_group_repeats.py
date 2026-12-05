"""`repeats_need_same_group`: one test template run once per answer group is not a repeat, a clash or a near copy."""

from __future__ import annotations

import pytest

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.schemas import AtomicTestsScoredOut, ContendersOut
from tests.test_atomic_tests import _answer, _draft, _write
from tests.test_bayes import _bay
from tests.test_cl2_v5 import V5

COLUMNS = ("T1", "T2", "T3")


def _columns(run) -> dict[tuple[str, str], str]:
    out = ContendersOut(groups=[{"name": c, "answers": f"region of column {c}"} for c in COLUMNS],
                        pieces=[{"group": c, "statement": f"Column {c} is {v}", "value": v}
                                for c in COLUMNS for v in ("cap", "zone", "pole")])
    ct.apply_contenders(run, out)
    return {(h.group, h.subject): h.id for h in run.state.hypotheses.values()}


def _per_column_score_tests(run) -> list[str]:
    return at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": f"For column {c}, how strongly are each candidate's marker genes enriched over the other columns?",
        "method": f"mean marker z-score in column {c}", "measures": f"marker enrichment in column {c}",
        "scores_group": c, "better": "higher"} for c in COLUMNS]))


@pytest.mark.parametrize("on,want", [(False, 1), (True, 3)])
def test_one_score_test_per_column_fills_the_slots_only_when_on(on, want):
    run = _bay(contender_k=3, repeats_need_same_group=on, **V5)
    _columns(run)
    ids = _per_column_score_tests(run)
    picked = at.pick(run, 3)
    assert len(picked) == want and picked[0].id == ids[0]


def test_a_second_test_of_the_same_column_is_still_a_repeat():
    run = _bay(contender_k=3, repeats_need_same_group=True, **V5)
    _columns(run)
    [t1, t2] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "For column T1, how strongly are each candidate's marker genes enriched over the other columns?",
        "method": m, "measures": "marker enrichment in column T1", "scores_group": "T1", "better": "higher"}
        for m in ("mean marker z-score in column T1", "median marker z-score in column T1")]))
    assert [t.id for t in at.pick(run, 3)] == [t1]
    s = run.state.atests
    assert at._repeat(run, s[t2], s[t1])


def test_groups_of_a_rule_test_are_the_groups_of_the_pieces_its_rules_name():
    run = _bay(repeats_need_same_group=True)
    ids = _columns(run)
    [a, b, both] = _write(run, _draft("first?", [{"when": "yes", "rule_out": [ids[("T1", "cap")]]},
                                                 {"when": "no", "rule_out": [ids[("T1", "zone")]]}]),
                          _draft("second?", [{"when": "yes", "weaken": [ids[("T2", "cap")]]},
                                             {"when": "no", "rule_out": [ids[("T2", "pole")]]}]),
                          _draft("third?", [{"when": "yes", "rule_out": [ids[("T1", "pole")]]},
                                            {"when": "no", "rule_out": [ids[("T2", "zone")]]}]))
    assert at.groups_of(run, a) == {"T1"} and at.groups_of(run, b) == {"T2"} and at.groups_of(run, both) == {"T1", "T2"}
    assert not at.same_group(run, a, b) and at.same_group(run, a, both) and at.same_group(run, b, both)
    off = _bay()
    assert at.same_group(off, a, b)


@pytest.mark.parametrize("on", [False, True])
def test_near_copies_of_different_columns_count_apart_only_when_on(on):
    run = _bay(repeats_need_same_group=on)
    ids = _columns(run)
    tests = []
    for c in ("T1", "T2"):
        d = _draft(f"is column {c} high?", [{"when": "yes", "rule_out": [ids[(c, "zone")], ids[(c, "pole")]]},
                                            {"when": "no", "rule_out": [ids[(c, "cap")]]}])
        d["measures"] = "marker level in the column"
        [t] = _write(run, d)
        _answer(run, t, "yes", "r1")
        t.reliability = 1.0
        tests.append(t)
    clusters = bayes._clusters(run, bayes.counted(run))
    assert len(clusters) == (2 if on else 1)
    ch = bayes.chances(run)
    if on:
        assert ch[ids[("T1", "cap")]] == pytest.approx(ch[ids[("T2", "cap")]])
        assert ch[ids[("T1", "cap")]] > 0.9
