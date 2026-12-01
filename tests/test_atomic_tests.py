"""`atomic_tests: true`: atomic tests with decision rules in place of yes/no claims, and
`contender_widen: evidence` (reopen a group only when the results go against its list)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sheldon import smoke
from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import AtomicResultOut, AtomicTestsOut, ClaimResultOut
from sheldon.methods.sheldon.state import SHELVED, State
from tests.test_contenders import _list, _run


def _at(odds="equal", **extra):
    params = dict(expect_grades=True, likely_strikes=2, contender_set=True, contender_odds=odds, contender_k=8,
                  atomic_tests=True, n_tests=3) | extra
    return _run("Which mutational signature is top?", **params)


def _pool(run, n, group="sig"):
    ids = _list(run, [f"S{i}" for i in range(n)], group)
    none = [h.id for h in run.state.live_pieces(group) if h.form == "none"][0]
    return [ids[f"S{i}"] for i in range(n)], none


def _draft(q, rules=None, method=None, **kw):
    return {"question": q, "method": method or f"run {q}", "rules": rules or [], **kw}


def _form(*tests):
    from sheldon.methods.sheldon.schemas import AtomicTestsNetOut  # noqa: PLC0415

    net = any(isinstance(t, dict) and "measures" in t for t in tests)
    return (AtomicTestsNetOut if net else AtomicTestsOut)(tests=list(tests))


def _write(run, *tests):
    return [run.state.atests[t] for t in at.apply_tests(run, _form(*tests))]


def _answer(run, t, answer, rule, tier="robust"):
    t.status = "picked"
    oid = at.apply_answer(run, t, AtomicResultOut(answer=answer, rule=rule, finding="printed numbers"), [])
    if oid and tier:
        run.state.observations[oid].tier = tier
    return oid


# ---- switch ----

@pytest.mark.parametrize("bad,msg", [({"contender_set": False}, "atomic_tests without contender_set"),
                                     ({"expects_check": True}, "atomic_tests with expects_check")])
def test_what_it_cannot_run_with_is_refused(bad, msg):
    with pytest.raises(ValueError, match=msg):
        _run("q", **(dict(expect_grades=True, contender_set=True, atomic_tests=True) | bad))


# ---- writing: the form checks ----

def test_hard_checks_send_the_form_back():
    run = _at()
    p, none = _pool(run, 4)
    need = at.tests_step(run).require
    ok_rules = [{"when": "above half", "rule_out": [p[0]]}, {"when": "half or below", "weaken": [p[1]]}]
    assert "has no method" in need(_form({"question": "q?", "method": "", "rules": ok_rules}))
    assert "fewer than two rules" in need(_form(_draft("q?", [{"when": "x", "rule_out": [p[0]]}])))
    assert "not live pieces" in need(_form(_draft("q?", [{"when": "a", "rule_out": ["h999"]}, {"when": "b"}])))
    assert "removes or weakens any piece" in need(_form(_draft("q?", [{"when": "a"}, {"when": "b"}])))
    both = [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "weaken": [p[0], p[1]]}]
    assert f"removes or weakens {p[0]}" in need(_form(_draft("q?", both)))
    dup = need(_form(_draft("q?", ok_rules, method="same"), _draft("other?", ok_rules, method="same")))
    assert "have the same method" in dup
    assert 'names the group "nope"' in need(_form(_draft("which?", names_candidate="nope")))


def test_soft_checks_send_back_once_then_log():
    run = _at()
    p, none = _pool(run, 4)
    need = at.tests_step(run).require
    one = _form(_draft("q?", [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "weaken": [p[1]]}]))
    assert "write 3" in need(one)
    nxt = need(one)  # too few again: kept and logged, then the next soft check speaks
    assert nxt and "write 3" not in nxt
    assert any(k == "atomic_tests.few" for k, _ in run.events)


def test_flat_grades_uncovered_and_named_conditions_are_sent_back_once():
    run = _at(n_tests=1)
    p, none = _pool(run, 3)
    need = at.tests_step(run).require
    flat = _form(_draft("q?", [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "rule_out": [p[1]]}]))
    assert "Use the whole scale" in need(flat)
    assert "no test removes or weakens " + p[2] in need(flat)
    assert need(flat) is None
    named = at.tests_step(run).require(_form(_draft("q?", [{"when": "the top is S1", "rule_out": [p[0]]},
                                                           {"when": "b", "weaken": [p[1]]}])))
    assert "conditions name pieces (S1)" in named


def test_a_repeat_of_a_test_already_run_is_sent_back_and_never_picked():
    run = _at(n_tests=1)
    p, none = _pool(run, 3)
    rules = [{"when": "a", "rule_out": [p[0], p[2]]}, {"when": "b", "weaken": [p[1]]}]
    [old] = _write(run, _draft("what share of reads map to the reference", rules, method="align all reads"))
    _answer(run, old, "40%", "r2")
    run.round = 2
    again = _draft("what share of the reads map to reference", rules, method="align all reads")
    assert "repeat ones already run" in at.tests_step(run).require(_form(again))
    [t] = _write(run, again)
    assert at.pick(run, 8) == [] and t.status == "proposed"


# ---- which-tests ----

def test_which_rules_cover_every_live_piece_and_an_answer_off_the_list():
    run = _at()
    p, none = _pool(run, 3)
    [t] = _write(run, _draft("which signature tops the fit?", names_candidate="sig", answer="name"))
    assert len(t.rules) == 4 and t.blank == "sig"
    assert t.rules[0]["match"] == p[0] and sorted(t.rules[0]["rule_out"]) == sorted([p[1], p[2], none])
    assert t.rules[-1]["when"] == at.NOT_LISTED and sorted(t.rules[-1]["rule_out"]) == sorted(p)
    [lean] = _write(run, _draft("which is top, roughly?", names_candidate="sig", grade="lean"))
    assert lean.rules[0]["rule_out"] == [] and len(lean.rules[0]["weaken"]) == 3


def test_name_matching():
    run = _at()
    p, none = _pool(run, 3)
    assert at.match(run, "sig", "S1") == (p[1], True)
    assert at.match(run, "sig", "top is s2 with 31%") == (p[2], True)
    assert at.match(run, "sig", "S9") == ("", False)
    assert at.match(run, "sig", "S1 and S2 tie") == ("", False)
    run.state.reject(run.state.hypotheses[p[0]], ["o1"], "r", 1)
    assert at.match(run, "sig", "S0") == (p[0], False)


def test_a_which_answer_naming_a_removed_piece_fires_not_listed():
    run = _at()
    p, none = _pool(run, 3)
    run.state.reject(run.state.hypotheses[p[0]], ["o1"], "r", 1)
    [t] = _write(run, _draft("which?", names_candidate="sig"))
    _answer(run, t, "S0", "found")
    assert t.rules[-1]["id"] == t.fired
    assert any(k == "atomic_tests.named_removed" for k, _ in run.events)


# ---- the odds and the pick ----

def test_a_which_test_over_63_pieces_is_expected_to_remove_about_62():
    run = _at()
    p, none = _pool(run, 62)  # 62 named + none of these = 63 live
    [t] = _write(run, _draft("which signature tops the fit?", names_candidate="sig"))
    assert t.score == pytest.approx(62.0, abs=0.01)
    # one yes/no claim about one piece, for comparison: about 2
    c = run.state.add_claim("S0 is top", "fit", "S0 top", "not", {p[0]: "strong true"} | {
        x: "strong false" for x in p[1:]}, 1)
    assert ct.expected(run, c) < 2.5


def test_rule_chances_and_removal_for_a_three_rule_number_test():
    run = _at()
    p, none = _pool(run, 3)  # 4 live, 0.25 each
    [t] = _write(run, _draft("what share?", [
        {"when": "above 99%", "rule_out": [p[1], p[2]]},
        {"when": "below 50%", "rule_out": [p[0]]},
        {"when": "50 to 99%", "weaken": [p[0]]}]))
    pr = at.p_rules(run, t, ct.shares(run))
    # S0 kept only by r1; S1, S2 kept by r2, r3; none kept by all three
    assert pr["r1"] == pytest.approx(0.25 + 0.25 / 3)
    assert pr["r2"] == pytest.approx(0.125 + 0.125 + 0.25 / 3)
    rem = at.removal(run, t, ct.shares(run))
    assert rem[p[1]] == pytest.approx(pr["r1"]) and rem[p[0]] == pytest.approx(pr["r2"] + 0.5 * pr["r3"])
    assert none not in rem


def test_the_set_prefers_tests_that_reach_new_pieces():
    run = _at()
    p, none = _pool(run, 6)
    a, b, c = _write(run,
                     _draft("q1?", [{"when": "x", "rule_out": [p[0]]}, {"when": "y", "rule_out": [p[1]]}], method="m1"),
                     _draft("q2?", [{"when": "x", "rule_out": [p[0]]}, {"when": "y", "rule_out": [p[1]]}], method="m2"),
                     _draft("q3?", [{"when": "x", "rule_out": [p[4]]}, {"when": "y", "rule_out": [p[5]]}], method="m3"))
    assert a.score == pytest.approx(b.score) == pytest.approx(c.score)  # alone, all three are worth the same
    picked = at.pick(run, 2)
    assert c in picked and not (a in picked and b in picked)  # never two aimed at the same pieces


# ---- answers, removal, strikes ----

def test_the_answer_carries_the_fired_rule_and_removes_on_robust_only():
    run = _at()
    p, none = _pool(run, 3)
    rules = [{"when": "above half", "rule_out": [p[0]], "weaken": [p[1]]}, {"when": "half or below", "rule_out": [p[2]]}]
    [t] = _write(run, _draft("what share?", rules))
    oid = _answer(run, t, "70%", "r1", tier="fragile")
    v = run.state.observations[oid].verdicts
    assert v[p[0]]["relation"] == "refutes" and v[p[1]]["relation"] == "refutes"
    assert v[p[2]]["relation"] == "supports" and none not in v
    assert ct.whittle(run) == [] and t.applied
    [t2] = _write(run, _draft("what share again?", rules, method="another way"))
    _answer(run, t2, "70%", "r1")
    assert ct.whittle(run) == [p[0]]
    assert run.state.hypotheses[p[1]].strikes == [t2.id]


def test_two_weakens_from_different_tests_remove_and_a_conflict_never_empties():
    run = _at()
    p, none = _pool(run, 2)
    for i in range(2):
        [t] = _write(run, _draft(f"q{i}?", [{"when": "a", "weaken": [p[0]]}, {"when": "b", "rule_out": [p[1]]}],
                                 method=f"m{i}"))
        _answer(run, t, "a", "r1")
    assert ct.whittle(run) == [p[0]]
    [t] = _write(run, _draft("q9?", [{"when": "a", "rule_out": [p[1], none]}, {"when": "b"}], method="m9"))
    _answer(run, t, "a", "r1")
    assert ct.whittle(run) == []
    assert any(k == "contenders.conflict" for k, _ in run.events)


def test_unclear_and_no_rule_change_nothing():
    run = _at()
    p, none = _pool(run, 2)
    rules = [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "rule_out": [p[1]]}]
    [t] = _write(run, _draft("q?", rules))
    oid = _answer(run, t, "", "unclear")
    assert t.status == "unclear" and run.state.observations[oid].verdicts == {}
    [t2] = _write(run, _draft("q2?", rules, method="m2"))
    oid2 = _answer(run, t2, "7", "none")
    assert t2.status == "done" and t2.fired == "" and run.state.observations[oid2].verdicts == {}


def test_evidence_weights_for_pieces_at_risk_that_survived():
    run = _at("evidence")
    p, none = _pool(run, 3)
    [t] = _write(run, _draft("q?", [{"when": "a", "weaken": [p[1]]},
                                    {"when": "b", "rule_out": [p[0]], "weaken": [p[2]]}]))
    _answer(run, t, "a", "r1")
    ct.whittle(run)
    w = ct.weights(run)
    assert w[p[0]] == 2.0 and w[p[2]] == 1.5 and w[p[1]] == 0.5 and w[none] == 1.0
    eq = _at("equal")
    q, _ = _pool(eq, 3)
    assert len(set(ct.shares(eq).values())) == 1


# ---- widen: evidence ----

def _ev(**extra):
    return _at(contender_widen="evidence", **extra)


def test_one_named_piece_left_alone_does_not_reopen_and_can_settle():
    run = _ev()
    p, none = _pool(run, 2)
    run.state.reject(run.state.hypotheses[p[1]], ["o1"], "r", 1)
    run.round = 2
    assert ct.needed(run)[0] == []  # S0 + none of these: no reopening on size alone
    run.state.reject(run.state.hypotheses[none], ["o1"], "r", 2)
    assert ct.settled(run)


def test_a_conflict_on_the_last_survivor_reopens_and_is_not_settled():
    run = _ev()
    p, none = _pool(run, 2)
    run.state.reject(run.state.hypotheses[p[1]], ["o1"], "r", 1)
    run.state.reject(run.state.hypotheses[none], ["o1"], "r", 1)
    assert ct.settled(run)
    [t] = _write(run, _draft("q?", [{"when": "a", "rule_out": [p[0]]}, {"when": "b"}]))
    _answer(run, t, "a", "r1")
    assert ct.whittle(run) == []
    assert not ct.settled(run) and ct.needed(run)[0] == ["sig"]


def test_a_strike_on_the_last_named_piece_reopens():
    run = _ev()
    p, none = _pool(run, 2)
    run.state.reject(run.state.hypotheses[p[1]], ["o1"], "r", 1)
    [t] = _write(run, _draft("q?", [{"when": "a", "weaken": [p[0]]}, {"when": "b", "rule_out": [none]}]))
    _answer(run, t, "a", "r1")
    ct.whittle(run)
    assert "sig" in run.state.reopen_now and ct.needed(run)[0] == ["sig"]


def test_none_of_these_winning_reopens():
    run = _ev()
    p, none = _pool(run, 3)
    [t] = _write(run, _draft("which?", names_candidate="sig", grade="lean"))
    _answer(run, t, "something else", "found")
    ct.whittle(run)
    assert "sig" in run.state.reopen_now and not ct.settled(run)
    assert all(len(run.state.hypotheses[x].strikes) == 1 for x in p)


def test_widen_true_keeps_its_old_behaviour():
    run = _run(contender_widen=True)
    ids = _list(run, ["a1", "b1"], group="g")
    run.state.reject(run.state.hypotheses[ids["b1"]], ["o1"], "r", 1)
    run.round = 2
    assert ct.needed(run)[0] == ["g"]
    c = run.state.add_claim("x", "t", "y", "n", {ids["a1"]: "true"}, 2)
    c.status = "picked"
    run.state.reject([h for h in run.state.live_pieces("g") if h.form == "none"][0], ["o1"], "r", 2)
    oid = ct.apply_test(run, c, ClaimResultOut(outcome="false", finding="n"), [])
    run.state.observations[oid].tier = "robust"
    ct.whittle(run)
    assert "g" in run.state.reopen_now and ct.settled(run)  # old: the conflict asks to reopen, but it settles


# ---- prompts, history, snapshot, loop, configs ----

def test_the_prompts_render_and_the_runner_is_blind():
    run = _at()
    p, none = _pool(run, 3)
    [t] = _write(run, _draft("what share?", [{"when": "above half", "rule_out": [p[0]]},
                                             {"when": "half or below", "weaken": [p[1], p[2]]}]))
    [w] = _write(run, _draft("which tops?", names_candidate="sig"))
    sysp = render("tests", **at.tests_step(run).context).system
    assert "Write 3 tests" in sysp and "8 will be run this round" in sysp
    user = render("test_run", **at.run_step(run, t).context).user
    assert "r1: if above half" in user and "S0" not in user and "S1" not in user
    which = render("test_run", **at.run_step(run, w).context).user
    assert "S0" not in which and "the answer is" not in which


def test_the_history_is_one_line_per_test():
    run = _at()
    p, none = _pool(run, 2)
    [t] = _write(run, _draft("what share?", [{"when": "above half", "rule_out": [p[0]], "then": "check the tail"},
                                             {"when": "half or below", "rule_out": [p[1]]}]))
    _answer(run, t, "70%", "r1")
    line = run.state.render_atests()
    assert line.count("\n") == 0 and "-> 70% (r1: above half, robust): rules out S0; then: check the tail" in line
    fin = ct.block(run, "finalize")
    assert "**Tests run**" in fin


def test_the_state_survives_a_snapshot():
    run = _at()
    p, none = _pool(run, 2)
    _write(run, _draft("q?", [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "weaken": [p[1]]}]))
    back = State.restore(json.loads(json.dumps(run.state.snapshot())))
    assert back.atests["t1"].rules == run.state.atests["t1"].rules


def test_no_domain_examples_in_the_prompts():
    root = Path(__file__).resolve().parents[1] / "sheldon/methods/sheldon/prompts"
    text = (root / "tests.prompt").read_text() + (root / "test_run.prompt").read_text()
    for word in ("gene", "signature", "drug", "disease", "fruit", "tomato", "SBS", "NNLS"):
        assert word.lower() not in text.lower()


async def test_the_loop_runs_offline():
    summary = await smoke.run("staged", params={
        "denoise": True, "reject": True, "contenders": True, "contender_kinds": 4, "contender_widen": "evidence",
        "expect_grades": True, "contender_set": True, "atomic_tests": True, "n_tests": 12, "contender_k": 8})
    assert summary["errors"] == 0 and summary["n"] == 3


def test_the_configs():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = Path(__file__).resolve().parents[1] / "configs/biomysterybench"
    eq = Config.load(root / "55_atomic_tests_equal.yaml")
    ev = Config.load(root / "56_atomic_tests_evidence.yaml")
    assert eq.tasks == ev.tasks == "hb048,hb028" and eq.max_rounds == ev.max_rounds == 5
    for cfg in (eq, ev):
        assert cfg.params["atomic_tests"] and cfg.params["contender_set"] and cfg.params["n_tests"] == 12
        assert cfg.params["contender_k"] == 8 and cfg.params["contender_widen"] == "evidence"
        assert not cfg.params["expects_check"] and cfg.params["denoise_max_findings"] == 12
    assert eq.params["contender_odds"] == "equal" and ev.params["contender_odds"] == "evidence"
    assert eq.tag != ev.tag


def test_removed_pieces_stay_removed():
    run = _at()
    p, none = _pool(run, 3)
    [t] = _write(run, _draft("q?", [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "weaken": [p[1]]}]))
    _answer(run, t, "a", "r1")
    ct.whittle(run)
    assert run.state.hypotheses[p[0]].status == SHELVED


# ---- pick_score: survive (favour tests that cut a group about in half) ----

def test_survive_scores_a_strong_which_test_over_31_at_about_1():
    run = _at(pick_score="survive")
    p, none = _pool(run, 30)  # 30 named + none of these = 31 live
    [t] = _write(run, _draft("which signature tops the fit?", names_candidate="sig"))
    assert t.score == pytest.approx(30 / 31, abs=0.01)  # every answer removes 30 of 31: f = 30/31
    old = _at()
    _pool(old, 30)
    [o] = _write(old, _draft("which signature tops the fit?", names_candidate="sig"))
    assert o.score == pytest.approx(30.0, abs=0.01)  # the default score is unchanged


def test_survive_scores_a_lean_which_test_over_36_at_about_half():
    run = _at(pick_score="survive")
    _pool(run, 35)
    [t] = _write(run, _draft("which is lowest?", names_candidate="sig", grade="lean"))
    assert t.score == pytest.approx(35 * 0.5 / 36, abs=0.01)


def test_survive_scores_a_half_cut_highest():
    run = _at(pick_score="survive")
    p, none = _pool(run, 9)  # 10 live
    half, rest = p[:5], p[5:] + [none]
    [cut, which] = _write(run, _draft("what share?", [{"when": "above 10%", "rule_out": rest},
                                                      {"when": "10% or below", "rule_out": half}]),
                          _draft("which tops?", names_candidate="sig"))
    assert cut.score == pytest.approx(10 * 0.5 * 0.5)  # each rule fires 1/2, removes 5, keeps 1/2
    assert cut.score > which.score
    assert at.pick(run, 1) == [cut]


def test_survive_discounts_a_rule_touching_a_well_supported_piece_more():
    run = _at(pick_score="survive")
    p, none = _pool(run, 3)  # 4 live
    [t] = _write(run, _draft("what share?", [{"when": "high", "rule_out": [p[0]]}, {"when": "low", "rule_out": [p[1]]}]))
    even = {x: 0.25 for x in p + [none]}
    lop = {p[0]: 0.7, p[1]: 0.1, p[2]: 0.1, none: 0.1}
    pr = at.p_rules(run, t, lop)
    rem = at.removal(run, t, lop)
    assert rem[p[0]] == pytest.approx(pr["r1"] * (1 - 0.7))  # r1 removes S0, 70% of the odds
    assert rem[p[1]] == pytest.approx(pr["r2"] * (1 - 0.1))  # r2 removes S1, 10% of the odds
    assert at.removal(run, t, even)[p[0]] == pytest.approx(at.p_rules(run, t, even)["r1"] * 0.75)


# ---- test_guidance ----

def test_guidance_makes_an_answer_off_the_list_strike_nobody():
    run = _at(test_guidance=True)
    p, none = _pool(run, 3)
    [t] = _write(run, _draft("which signature tops the fit?", names_candidate="sig", grade="lean"))
    assert t.rules[-1]["when"] == at.NOT_LISTED and t.rules[-1]["weaken"] == t.rules[-1]["rule_out"] == []
    _answer(run, t, "S9", "found")
    assert t.fired == t.rules[-1]["id"]
    ct.whittle(run)
    assert all(not run.state.hypotheses[x].strikes for x in p)
    off = _at()
    _pool(off, 3)
    [o] = _write(off, _draft("which signature tops the fit?", names_candidate="sig", grade="lean"))
    assert len(o.rules[-1]["weaken"]) == 3  # off: today's rule


def test_guidance_and_survive_lines_render_only_when_on():
    run = _at()
    _pool(run, 3)
    base = render("tests", **at.tests_step(run).context).system
    on = _at(test_guidance=True, pick_score="survive")
    _pool(on, 3)
    sysp = render("tests", **at.tests_step(on).context).system
    for line in ("Not seeing something is not evidence against a piece", "The top of a ranking",
                 "differ only in a filter", "cut the live pieces roughly in half"):
        assert line in sysp and line not in base
    assert "expected to remove the most live pieces" in base and "expected to remove the most" not in sysp


def test_config_57():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = Path(__file__).resolve().parents[1] / "configs/biomysterybench"
    cfg = Config.load(root / "57_atomic_tests_guided.yaml")
    assert cfg.params["pick_score"] == "survive" and cfg.params["test_guidance"] is True
    assert cfg.params["contender_odds"] == "equal" and cfg.params["atomic_tests"] and cfg.max_rounds == 5
    assert len(cfg.tasks.split(",")) == 6
    assert cfg.params["n_tests"] == 9 and cfg.params["contender_k"] == 5


# ---- test_kinds ----

TWO = ["yes/no", "category"]


def test_two_kinds_send_back_which_name_and_number():
    for draft in (_draft("which tops?", names_candidate="sig"),
                  _draft("what share?", [{"when": "above 5%", "rule_out": ["h1"]}, {"when": "5% or below", "weaken": ["h2"]}],
                         answer="number"),
                  _draft("what is it called?", [{"when": "a", "rule_out": ["h1"]}, {"when": "b", "weaken": ["h2"]}],
                         answer="name")):
        run = _at(test_kinds=TWO)
        _pool(run, 3)
        msg = at._need_tests(run)(_form(draft))
        assert msg and "does not allow" in msg


def test_two_kinds_pass_yes_no_and_category_and_read_a_missing_kind():
    run = _at(test_kinds=TWO)
    p, none = _pool(run, 3)
    yn = AtomicTestsOut.model_validate({"tests": [
        {"question": "is it up?", "method": "m1", "rules": [{"when": "yes", "rule_out": [p[0]]}, {"when": "no", "weaken": [p[1]]}]},
        {"question": "low, mid or high?", "method": "m2", "answer": "category",
         "rules": [{"when": "low", "rule_out": [p[2]]}, {"when": "mid", "weaken": [p[0]]}, {"when": "high", "weaken": [p[1]]}]}]})
    assert at.kind_of(run, yn.tests[0]) == "yes/no"
    made = [run.state.atests[t] for t in at.apply_tests(run, yn)]
    assert [t.answer_type for t in made] == ["yes/no", "category"]
    run2 = _at(test_kinds=TWO)
    _pool(run2, 3)
    assert at._need_tests(run2)(yn) is None or "does not allow" not in at._need_tests(run2)(yn)


def test_with_number_allows_a_single_number_but_not_which_or_name():
    run = _at(test_kinds=TWO + ["number"])
    p, none = _pool(run, 3)
    num = _draft("how many?", [{"when": "below 10", "rule_out": [p[0]]}, {"when": "10 or more", "weaken": [p[1]]}],
                 answer="number")
    msg = at._need_tests(run)(_form(num))
    assert not msg or "does not allow" not in msg
    assert "does not allow" in at._need_tests(run)(_form(_draft("which?", names_candidate="sig")))
    t = _write(run, num, _draft("which?", names_candidate="sig"))
    assert len(t) == 1 and t[0].answer_type == "number"
    assert any(k == "atomic_tests.kind_dropped" for k, _ in run.events)


def test_kind_prompts():
    texts = {}
    for name, ks in (("all", None), ("two", TWO), ("num", TWO + ["number"])):
        run = _at(test_guidance=True, **({"test_kinds": ks} if ks else {}))
        p, _ = _pool(run, 3)
        [t] = _write(run, _draft("is it up?", [{"when": "yes", "rule_out": [p[0]]}, {"when": "no", "weaken": [p[1]]}],
                                 answer="yes/no"))
        texts[name] = (render("tests", **at.tests_step(run).context).system,
                       render("test_run", **at.run_step(run, t).context).system)
    allp, two, num = texts["all"][0], texts["two"][0], texts["num"][0]
    assert "names_candidate" in allp and "a name, a number, a share or a count" in allp
    assert "names_candidate" not in two and "Do not ask for a bare number or a name" in two
    assert "Write one rule per outcome." in two and "single number" not in two
    assert "names_candidate" not in num and "or a single number" in num and "Do not ask for a name." in num
    assert "range of the number" in num and "Ask for a single number" in num
    assert "the value, number, share or name" in texts["all"][1]
    assert "give yes, no, or the named outcome" in texts["two"][1]
    assert "or the single number" in texts["num"][1]


def test_configs_58():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = Path(__file__).resolve().parents[1] / "configs/biomysterybench"
    a = Config.load(root / "58a_atomic_two_kinds.yaml")
    b = Config.load(root / "58b_atomic_with_number.yaml")
    assert a.params["test_kinds"] == TWO and b.params["test_kinds"] == TWO + ["number"]
    for c in (a, b):
        assert c.params["pick_score"] == "survive" and c.params["test_guidance"] and c.params["n_tests"] == 9
        assert c.params["contender_k"] == 5 and len(c.tasks.split(",")) == 6 and c.max_rounds == 5
    assert a.tag != b.tag


# ---- final_check (the last piece must have survived a test that could remove it) ----

def _last_piece(run):
    p, none = _pool(run, 2)  # S0, S1 + none of these
    run.state.reject(run.state.hypotheses[p[1]], ["o0"], "r", 1)
    run.state.reject(run.state.hypotheses[none], ["o0"], "r", 1)
    return p[0]


def test_final_check_reopens_a_group_whose_last_piece_no_test_could_have_removed():
    run = _at(final_check=True)
    last = _last_piece(run)
    assert ct.settled(run)
    assert ct.check_final(run) == ["sig"]
    assert not ct.settled(run) and "sig" in ct.needed(run)[0]
    assert ct.contenders_step(run, later=True).context["unsupported"] == "sig"
    run.state.reopen_now.discard("sig")
    assert ct.check_final(run) == []  # once per group
    assert last in {h.id for h in run.state.live_pieces("sig")}


def test_final_check_accepts_a_last_piece_that_survived_a_test():
    run = _at(final_check=True)
    last = _last_piece(run)
    [t] = _write(run, _draft("is it above 10%?", [{"when": "yes", "rule_out": []}, {"when": "no", "rule_out": [last]}]))
    _answer(run, t, "yes", "r1")
    assert not at.corroborated(run, last)  # an answer counts once it is applied
    ct.whittle(run)
    assert at.corroborated(run, last)
    assert ct.check_final(run) == [] and ct.settled(run)


def test_final_check_before_the_last_round_reopens_an_unsettled_group_with_no_supported_piece():
    run = _at(final_check=True)
    p, _none = _pool(run, 2)
    assert not ct.settled(run)
    assert ct.check_final(run) == []  # not settled, and not the round before the last
    assert ct.check_final(run, last_round_next=True) == ["sig"]
    assert not ct.settled(run) and "sig" in ct.needed(run)[0]
    run.state.reopen_now.discard("sig")
    assert ct.check_final(run, last_round_next=True) == []  # once per group


def test_final_check_before_the_last_round_accepts_a_group_with_a_supported_piece():
    run = _at(final_check=True)
    p, _none = _pool(run, 2)
    [t] = _write(run, _draft("is it above 10%?", [{"when": "yes", "rule_out": [p[1]]}, {"when": "no", "rule_out": [p[0]]}]))
    _answer(run, t, "yes", "r1")
    ct.whittle(run)
    assert ct.check_final(run, last_round_next=True) == []


def test_without_the_switch_nothing_is_reopened():
    run = _at()
    _last_piece(run)
    assert ct.check_final(run) == [] and ct.settled(run)


# ---- net_strikes ----

def _mark(run, measures, hit, kept_by_other, q=None):
    """A robust two-outcome test whose first outcome weakens `hit` and whose second would rule out
    `kept_by_other`; the first outcome comes up."""
    [t] = _write(run, _draft(q or f"is {measures} high?", [{"when": "high", "weaken": hit},
                                                           {"when": "low", "rule_out": kept_by_other}],
                             method=f"measure {measures} {len(run.state.atests)}", measures=measures))
    _answer(run, t, "high", "r1")
    ct.whittle(run)
    return t


def test_support_is_recorded_from_robust_answers_only_once_per_test():
    run = _at(net_strikes=True)
    p, none = _pool(run, 3)
    [t] = _write(run, _draft("high or low?", [{"when": "high", "weaken": [p[0]]},
                                              {"when": "low", "rule_out": [p[1]], "weaken": [p[2]]}], measures="level"))
    _answer(run, t, "high", "r1")
    ct.whittle(run)
    H = run.state.hypotheses
    assert H[p[1]].support == {t.id: 1.0} and H[p[2]].support == {t.id: 0.5}  # ruled out vs weakened elsewhere
    assert H[none].support == {} and H[p[0]].strikes == [t.id]  # never at risk / struck
    ct.whittle(run)  # applied once
    assert H[p[1]].support == {t.id: 1.0}
    run2 = _at(net_strikes=True)
    q, _ = _pool(run2, 3)
    [u] = _write(run2, _draft("high or low?", [{"when": "high", "weaken": [q[0]]}, {"when": "low", "rule_out": [q[1]]}],
                              measures="level"))
    _answer(run2, u, "high", "r1", tier="fragile")
    ct.whittle(run2)
    assert not run2.state.hypotheses[q[1]].support and not run2.state.hypotheses[q[0]].strikes


def test_strikes_minus_support_decides_and_a_rule_out_still_removes():
    run = _at(net_strikes=True)
    p, none = _pool(run, 3)
    H = run.state.hypotheses
    _mark(run, "backing quantity", [p[1]], [p[0]])  # p0 gets support 1
    assert sum(H[p[0]].support.values()) == 1
    _mark(run, "first quantity", [p[0]], [p[1]])
    _mark(run, "second quantity", [p[0]], [p[1]])
    assert len(H[p[0]].strikes) == 2 and H[p[0]].status != SHELVED  # 2 - 1 = 1: kept
    _mark(run, "third quantity", [p[0]], [p[1]])
    assert H[p[0]].status == SHELVED and "support 1" in H[p[0]].reason  # 3 - 1 = 2: crossed off
    [t] = _write(run, _draft("is it there?", [{"when": "yes", "rule_out": [p[2]]}, {"when": "no", "weaken": [none]}],
                             measures="presence"))
    H[p[2]].support["tx"] = 5.0
    _answer(run, t, "yes", "r1")
    ct.whittle(run)
    assert H[p[2]].status == SHELVED  # support never stops a rule-out


def test_one_strike_per_measurement():
    run = _at(net_strikes=True)
    p, none = _pool(run, 3)
    H = run.state.hypotheses
    _mark(run, "ratio of knockout to control", [p[0]], [p[1]])
    _mark(run, "ratio of knockout to control", [p[0]], [p[1]])  # same measurement: does not count
    assert len(H[p[0]].strikes) == 1 and H[p[0]].status != SHELVED
    assert any(k == "contenders.same_measure" for k, _ in run.events)
    assert len(H[p[1]].support) == 1  # the support from the copy does not count either
    _mark(run, "share of ids in a range", [p[0]], [p[1]])  # a different measurement does
    assert H[p[0]].status == SHELVED
    assert at.same_measure("knockout control ratio gene", "knockout control ratio gene")
    assert not at.same_measure("knockout control ratio gene", "absolute drop raw counts")


def test_net_strikes_off_keeps_two_strikes_and_no_support():
    run = _at()
    p, none = _pool(run, 3)
    H = run.state.hypotheses
    _mark(run, "backing quantity", [p[1]], [p[0]])
    _mark(run, "first quantity", [p[0]], [p[1]])
    _mark(run, "first quantity", [p[0]], [p[1]])
    assert not H[p[0]].support and H[p[0]].status == SHELVED  # today's rule: any 2 strikes


def test_measures_field_schema_prompt_and_soft_check():
    run = _at(net_strikes=True)
    p, none = _pool(run, 3)
    step = at.tests_step(run)
    assert step.schema.__name__ == "AtomicTestsNetOut"
    assert "`measures`" in render("tests", **step.context).system
    msg = at._need_tests(run)(AtomicTestsOut.model_validate({"tests": [
        {"question": "q?", "method": "m", "rules": [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "weaken": [p[1]]}]}]}))
    assert msg and "name no measurement" in msg
    off = _at()
    _pool(off, 3)
    s2 = at.tests_step(off)
    assert s2.schema.__name__ == "AtomicTestsOut" and "`measures`" not in render("tests", **s2.context).system
    [t] = _write(run, _draft("q?", [{"when": "a", "rule_out": [p[0]]}, {"when": "b", "weaken": [p[1]]}], measures="a level"))
    back = State.restore(json.loads(json.dumps(run.state.snapshot())))
    assert back.atests[t.id].measures == "a level"


def test_support_survives_a_snapshot_and_config_59():
    from sheldon.core.config import Config  # noqa: PLC0415

    run = _at(net_strikes=True)
    p, none = _pool(run, 3)
    _mark(run, "backing quantity", [p[1]], [p[0]])
    back = State.restore(json.loads(json.dumps(run.state.snapshot())))
    assert back.hypotheses[p[0]].support == run.state.hypotheses[p[0]].support and back.hypotheses[p[0]].measured
    cfg = Config.load(Path(__file__).resolve().parents[1] / "configs/biomysterybench/59a_net_two_kinds.yaml")
    assert cfg.params["net_strikes"] is True and cfg.params["contender_widen"] is False
    assert cfg.params["test_kinds"] == ["yes/no", "category"] and cfg.params["pick_score"] == "survive"
    b = Config.load(Path(__file__).resolve().parents[1] / "configs/biomysterybench/59b_net_with_number.yaml")
    assert b.params["test_kinds"] == ["yes/no", "category", "number"] and b.params["net_strikes"] is True
    assert b.params["contender_widen"] is False and b.tag != cfg.tag
