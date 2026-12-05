"""`contender_update: bayes`: chances instead of strikes, reliability from rerun agreement,
info-gain picking, pruning, the 90% stop, and `contender_none` / `contender_widen: bayes`."""

from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace

import pytest

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes, denoise
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import ContendersOutKindBack
from sheldon.methods.sheldon.state import SHELVED, State
from tests.test_atomic_tests import _answer, _draft, _write
from tests.test_contenders import _list, _run

ROOT = Path(__file__).resolve().parents[1]
WORDS = ["alpha quantity", "beta quantity", "gamma quantity", "delta quantity"]


def _bay(**extra):
    params = dict(expect_grades=True, likely_strikes=2, contender_set=True, contender_k=5, atomic_tests=True,
                  n_tests=3, contender_update="bayes", pick_score="info", contender_none=False) | extra
    return _run("Which fruit is it?", **params)


def _test(run, rules, q="is it so?", measures="", r=1.0, fired="r1", answer="yes"):
    """A written, answered and checked test: rule `fired` came up, with reliability r."""
    d = _draft(q, rules)
    if measures:
        d["measures"] = measures
    [t] = _write(run, d)
    _answer(run, t, answer, fired)
    t.reliability = r
    return t


def _four(run):
    ids = _list(run, ["tomato", "C", "A", "B"], group="fruit")
    return ids, [{"when": "yes", "rule_out": [ids["A"], ids["B"]]},
                 {"when": "no", "rule_out": [ids["tomato"]], "weaken": [ids["C"]]}]


# ---- the switch ----

@pytest.mark.parametrize("bad,msg", [
    ({"atomic_tests": False, "contender_set": False}, "bayes without atomic_tests"),
    ({"contender_update": "strikes"}, "pick_score: info without"),
    ({"contender_widen": "bayes"}, "contender_widen: bayes without"),
])
def test_what_it_cannot_run_with_is_refused(bad, msg):
    with pytest.raises(ValueError, match=msg):
        _bay(**bad)


def test_off_by_default():
    run = _run("q", atomic_tests=True, contender_set=True)
    assert not bayes.on(run)


def test_no_none_of_these_when_switched_off():
    run = _bay()
    _list(run, ["x", "y"])
    assert not [h for h in run.state.pieces() if h.form == ct.NONE_FORM]
    on = _bay(contender_none=True)
    _list(on, ["x", "y"])
    assert len([h for h in on.state.pieces() if h.form == ct.NONE_FORM]) == 1


# ---- likelihood and the update ----

def test_a_piece_every_outcome_keeps_does_not_move():
    lk = bayes.likelihood(SimpleNamespace(rules=[{"id": "r1", "rule_out": [], "weaken": []},
                                                 {"id": "r2", "rule_out": [], "weaken": []}]), "p", 0.35, 0.05)
    assert lk == {"r1": 0.5, "r2": 0.5}


def test_the_worked_example_at_r_1_0_4_and_0():
    for r, want in ((1.0, (0.5325, 0.4142, 0.0266)), (0.4, (0.3557, 0.3113, 0.1665)), (0.0, (0.25, 0.25, 0.25))):
        run = _bay()
        ids, rules = _four(run)
        _test(run, rules, r=r)
        ch = bayes.chances(run)
        assert ch[ids["tomato"]] == pytest.approx(want[0], abs=1e-3)
        assert ch[ids["C"]] == pytest.approx(want[1], abs=1e-3)
        assert ch[ids["A"]] == pytest.approx(want[2], abs=1e-3) and ch[ids["B"]] == pytest.approx(want[2], abs=1e-3)
        assert sum(ch.values()) == pytest.approx(1.0)


def test_a_bet_that_comes_up_gains_and_weaken_falls_less_than_rule_out():
    run = _bay()
    ids = _list(run, ["bet", "flat", "weak", "out"], group="fruit")
    _test(run, [{"when": "yes", "weaken": [ids["weak"]], "rule_out": [ids["out"]]},
                {"when": "no", "rule_out": [ids["bet"]]}])
    ch = bayes.chances(run)
    assert ch[ids["bet"]] > ch[ids["flat"]] > ch[ids["weak"]] > ch[ids["out"]]


def test_unclear_no_rule_and_unchecked_answers_move_nothing():
    run = _bay()
    ids, rules = _four(run)
    _test(run, rules, fired="unclear", answer="")
    _test(run, rules, q="another?", fired="none", answer="neither")
    t = _test(run, rules, q="third?")
    t.reliability = -1.0  # not yet checked
    assert set(bayes.chances(run).values()) == {0.25}


def test_near_copies_count_once():
    one, three = _bay(), _bay()
    ids1, rules1 = _four(one)
    _test(one, rules1, measures="ratio of counts")
    ids3, rules3 = _four(three)
    for i, m in enumerate(("ratio of counts", "Ratio of counts", "ratio of counts.")):
        _test(three, rules3, q=f"q{i}?", measures=m)
    assert bayes.chances(three)[ids3["tomato"]] == pytest.approx(bayes.chances(one)[ids1["tomato"]])
    other = _bay()
    ids2, rules2 = _four(other)
    for i, m in enumerate(("ratio of counts", "length of the gene")):
        _test(other, rules2, q=f"q{i}?", measures=m)
    assert bayes.chances(other)[ids2["tomato"]] > bayes.chances(one)[ids1["tomato"]]


def test_shares_and_the_writer_see_the_chances():
    run = _bay()
    ids, rules = _four(run)
    _test(run, rules)
    assert ct.shares(run) == bayes.chances(run)
    assert "chance 0.53" in ct.render_pieces(run)


# ---- reliability from reruns ----

def _check(run, t, values, rules, tier="robust", printed=None):
    printed = " ".join(v for v, _ in values) if printed is None else printed
    out = denoise.DenoiseBayesOut(findings=[{"observation": t.observation, "tier": tier, "statement": "held",
                                             "reruns": [{"variant": f"v{i}", "value": v, "rule": r}
                                                        for i, (v, r) in enumerate(values)]}])
    retr = [SimpleNamespace(id="r9", result=SimpleNamespace(render=lambda limit=0: f"output {printed}"))]
    denoise.apply_check(run, out, retr)
    return t.reliability


def _checked_test(run):
    ids, rules = _four(run)
    t = _test(run, rules, r=-1.0)
    return t, rules


def test_nine_of_ten_at_two_outcomes_is_0_8():
    run = _bay()
    t, rules = _checked_test(run)
    vals = [(f"0.4{i}", "r1") for i in range(9)] + [("0.71", "r2")]
    assert _check(run, t, vals, rules) == pytest.approx(0.8)
    assert t.agree == 9 and len(t.reruns) == 10


def test_untraced_and_missing_reruns_do_not_agree():
    run = _bay()
    t, rules = _checked_test(run)
    vals = [(f"0.4{i}", "r1") for i in range(10)]
    assert _check(run, t, vals, rules, printed="0.40 0.41 0.42 0.43 0.44 0.45 0.46 0.47 0.48") == pytest.approx(0.8)
    run2 = _bay()
    t2, rules2 = _checked_test(run2)
    assert _check(run2, t2, [(f"0.4{i}", "r1") for i in range(5)], rules2) == 0.0


def test_an_artifact_is_zero_even_when_every_rerun_agrees():
    run = _bay()
    t, rules = _checked_test(run)
    assert _check(run, t, [(f"0.4{i}", "r1") for i in range(10)], rules, tier="artifact") == 0.0


def test_the_check_sees_the_test_and_is_asked_for_reruns_once():
    run = _bay()
    t, _ = _checked_test(run)
    step = denoise.check_step(run, [run.state.observations[t.observation]])
    user = render("denoise", **step.context).user
    assert "Rule conditions: r1: yes; r2: no" in user and "rerun the test's method 10 times" in user
    out = denoise.DenoiseBayesOut(findings=[{"observation": t.observation, "tier": "robust", "statement": "s"}])
    assert "fewer than 10 reruns" in step.require(out)
    assert step.require(out) is None
    off = _run("q", atomic_tests=True, contender_set=True)
    assert "Reruns" not in render("denoise", **denoise.check_step(off, []).context | {"findings": []}).user


# ---- pruning, the stop, the pick ----

def test_prune_removes_far_behind_but_never_the_leader():
    run = _bay(bayes_prune=0.05)
    ids, rules = _four(run)
    _test(run, rules, measures=WORDS[0])
    assert bayes.prune(run) == []  # one perfect rule-out leaves A at exactly 0.05 x the leader: not below
    _test(run, rules, q="again?", measures=WORDS[1])
    removed = bayes.prune(run)
    assert set(removed) == {ids["A"], ids["B"]}
    assert run.state.hypotheses[ids["A"]].status == SHELVED and "fell below" in run.state.hypotheses[ids["A"]].reason
    assert sum(bayes.chances(run).values()) == pytest.approx(1.0)
    solo = _bay(bayes_prune=0.99)
    sid = _list(solo, ["only", "other"], group="fruit")
    _test(solo, [{"when": "yes", "rule_out": [sid["other"]]}, {"when": "no", "rule_out": [sid["only"]]}])
    bayes.prune(solo)
    assert [h.id for h in ct._live(solo)] == [sid["only"]]


def test_rank_only_removes_nothing():
    run = _bay(bayes_prune=0)
    _, rules = _four(run)
    _test(run, rules)
    assert bayes.prune(run) == [] and len(ct._live(run)) == 4


def test_settles_at_ninety_percent_not_on_none_of_these():
    run = _bay()
    ids = _list(run, ["a", "b"], group="fruit")
    assert not ct.settled(run)
    for i in range(3):
        _test(run, [{"when": "yes", "rule_out": [ids["b"]]}, {"when": "no", "rule_out": [ids["a"]]}],
              q=f"q{i}?", measures=WORDS[i])
    assert bayes.chances(run)[ids["a"]] >= 0.9 and ct.settled(run)
    on = _bay(contender_none=True)
    oid = _list(on, ["a", "b"], group="fruit")
    none = next(h.id for h in on.state.pieces() if h.form == ct.NONE_FORM)
    for i in range(3):
        _test(on, [{"when": "yes", "rule_out": [oid["a"], oid["b"]]}, {"when": "no", "rule_out": [none]}],
              q=f"q{i}?", measures=WORDS[i])
    assert bayes.chances(on)[none] >= 0.9 and not ct.settled(on)


def test_pool_stop_waits_until_each_group_has_few_near_the_leader():
    run = _bay(bayes_settle_pool=2, bayes_pool_ratio=0.25)
    ids = _list(run, ["a", "b", "c", "d"], group="fruit")
    assert not ct.settled(run)
    _test(run, [{"when": "yes", "rule_out": [ids["c"], ids["d"]]}, {"when": "no", "rule_out": [ids["a"], ids["b"]]}],
          q="half?", measures=WORDS[0])
    ch = bayes.chances(run)
    assert ch[ids["a"]] == pytest.approx(ch[ids["b"]]) and ch[ids["a"]] < 0.9
    assert sorted(h.id for h in bayes.pool(run, "fruit", ch)) == sorted([ids["a"], ids["b"]])
    assert ct.settled(run)
    one = _bay(bayes_settle_pool=1)
    oid = _list(one, ["a", "b", "c", "d"], group="fruit")
    _test(one, [{"when": "yes", "rule_out": [oid["c"], oid["d"]]}, {"when": "no", "rule_out": [oid["a"], oid["b"]]}],
          q="half?", measures=WORDS[0])
    assert not ct.settled(one)


def test_score_temper_scales_the_score_tests_log_factors(monkeypatch):
    from sheldon.methods.sheldon import score_tests

    logs = {}
    monkeypatch.setattr(score_tests, "chance_logs", lambda run, g, live: {p: logs.get(p, 0.0) for p in live})
    for temper, ratio in ((1.0, 4.0), (0.5, 2.0)):
        run = _bay(score_tests=True, bayes_score="row", score_temper=temper)
        ids = _list(run, ["a", "b"], group="fruit")
        logs.clear()
        logs[ids["a"]] = math.log(4.0)
        ch = bayes.chances(run)
        assert ch[ids["a"]] / ch[ids["b"]] == pytest.approx(ratio)


def test_info_gain_prefers_a_half_split_and_picks_by_it():
    run = _bay(contender_k=1)
    ids = _list(run, ["a", "b", "c", "d"], group="fruit")
    half, one = _write(run, _draft("half?", [{"when": "yes", "rule_out": [ids["c"], ids["d"]]},
                                              {"when": "no", "rule_out": [ids["a"], ids["b"]]}]),
                       _draft("just d?", [{"when": "yes", "rule_out": [ids["a"], ids["b"], ids["c"]]},
                                          {"when": "no", "rule_out": [ids["d"]]}]))
    ch, r = bayes.chances(run), bayes.expected_r(run)
    assert bayes.info_gain(run, half, ch, r) > bayes.info_gain(run, one, ch, r) > 0
    assert at.pick(run, 1) == [half]


def test_the_picker_skips_a_same_measure_test():
    run = _bay(contender_k=2)
    ids = _list(run, ["a", "b", "c", "d"], group="fruit")
    rules = [{"when": "yes", "rule_out": [ids["c"], ids["d"]]}, {"when": "no", "rule_out": [ids["a"], ids["b"]]}]
    d1, d2, d3 = _draft("one?", rules), _draft("two?", rules, method="m2"), _draft(
        "three?", [{"when": "yes", "rule_out": [ids["b"], ids["d"]]}, {"when": "no", "rule_out": [ids["a"], ids["c"]]}],
        method="m3")
    d1["measures"], d2["measures"], d3["measures"] = "count of reads", "Count of reads", "length of gene"
    t1, t2, t3 = _write(run, d1, d2, d3)
    assert {t.id for t in at.pick(run, 2)} == {t1.id, t3.id}


def test_whittle_logs_and_prunes():
    run = _bay(bayes_prune=0.05)
    ids, rules = _four(run)
    t = _test(run, rules, measures=WORDS[0])
    _test(run, rules, q="again?", measures=WORDS[1])
    removed = ct.whittle(run)
    assert set(removed) == {ids["A"], ids["B"]} and t.applied


# ---- contender_widen: bayes ----

def _widen_run():
    run = _bay(contender_none=True, contender_widen="bayes", contender_kinds=0, bayes_prune=0.05)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    none = next(h.id for h in run.state.pieces() if h.form == ct.NONE_FORM)
    return run, ids, none


def test_none_of_these_past_half_marks_the_group_and_is_never_pruned():
    run, ids, none = _widen_run()
    for i in range(2):
        _test(run, [{"when": "yes", "rule_out": [ids["a"], ids["b"], ids["c"]]}, {"when": "no", "rule_out": [none]}],
              q=f"q{i}?", measures=WORDS[i])
    assert bayes.chances(run)[none] >= 0.5
    ct.whittle(run)
    assert "fruit" in run.state.reopen_now and run.state.hypotheses[none].status != SHELVED
    assert ct.needed(run)[0] == ["fruit"]


def test_a_widen_brings_back_and_adds_then_restarts_at_equal_chances():
    run, ids, none = _widen_run()
    for i in range(2):
        _test(run, [{"when": "yes", "rule_out": [ids["a"], ids["b"]]}, {"when": "no", "rule_out": [none, ids["c"]]}],
              q=f"q{i}?", measures=WORDS[i])
    ct.whittle(run)
    gone = {h.id for h in run.state.pieces("fruit") if h.status == SHELVED}
    assert gone == {ids["a"], ids["b"]} and "fruit" in run.state.reopen_now
    run.round = 2
    step = ct.contenders_step(run, later=True)
    assert step.schema is ContendersOutKindBack or step.schema.__name__ == "ContendersOutBack"
    assert "Bring back or add at most 5" in render("contenders", **step.context).user
    out = step.schema(bring_back=[ids["a"], ids["b"]], pieces=[{"group": "fruit", "statement": "It is d", "value": "d"}])
    assert step.require(out) is None
    ct.apply_contenders(run, out)
    for g in ct.needed(run)[0]:  # what the round does after the list step
        run.state.reopen_now.discard(g)
        run.state.restart[g] = run.round
    live = ct._live(run, "fruit")
    assert {ids["a"], ids["b"]} <= {h.id for h in live} and len(live) == 5  # a, b back; c, none, new d
    ch = bayes.chances(run)
    assert all(v == pytest.approx(1 / 5) for v in ch.values())


def test_more_than_five_is_sent_back_once_and_a_bad_id_always():
    run, ids, none = _widen_run()
    run.state.reopen_now.add("fruit")
    step = ct.contenders_step(run, later=True)
    many = step.schema(pieces=[{"group": "fruit", "statement": f"It is n{i}", "value": f"n{i}"} for i in range(6)])
    assert "at most 5" in step.require(many)
    assert step.require(many) is None
    ct.apply_contenders(run, many)
    assert len([h for h in run.state.pieces("fruit") if h.subject.startswith("n") and h.form != ct.NONE_FORM]) == 5
    assert "not removed pieces" in step.require(step.schema(bring_back=[ids["a"]]))


def test_the_round_restarts_the_group(monkeypatch):
    run, ids, none = _widen_run()
    run.state.reopen_now.add("fruit")
    run.round = 3
    groups, _ = ct.needed(run)
    for g in groups:
        run.state.reopened[g] = run.round
        run.state.reopen_now.discard(g)
        if ct.widen_mode(run) == "bayes":
            run.state.restart[g] = run.round
    t = _test(run, [{"when": "yes", "rule_out": [ids["a"]]}, {"when": "no", "rule_out": [ids["b"]]}])
    t.round = 2  # run before the restart: ignored
    assert set(bayes.chances(run).values()) == {0.25}
    t.round = 3
    assert bayes.chances(run)[ids["a"]] < 0.25


# ---- state and configs ----

def test_state_round_trip():
    run = _bay()
    ids, rules = _four(run)
    t = _test(run, rules, r=0.6)
    t.reruns, t.agree = [{"variant": "v", "value": "1", "rule": "r1"}], 8
    run.state.restart["fruit"] = 2
    back = State.restore(run.state.snapshot())
    t2 = back.atests[t.id]
    assert (t2.reliability, t2.agree, t2.reruns) == (0.6, 8, t.reruns) and back.restart == {"fruit": 2}


def test_reliability_of():
    assert bayes.reliability_of(0.9, 2) == pytest.approx(0.8)
    assert bayes.reliability_of(0.5, 2) == 0.0 and bayes.reliability_of(1.0, 3) == 1.0
    assert bayes.reliability_of(0.2, 3) == 0.0 and bayes.reliability_of(1.0, 1) == 0.0


def test_entropy_matches_by_hand():
    assert bayes._entropy([0.5, 0.5]) == pytest.approx(math.log(2))


def test_the_writer_is_told_about_the_info_pick():
    run = _bay()
    _list(run, ["a", "b"])
    sysp = render("tests", **at.tests_step(run).context).system
    assert "expected to tell the most" in sysp and "`measures`" in sysp


def test_configs_60():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = ROOT / "configs/biomysterybench"
    a, b, c = (Config.load(root / f) for f in ("60a_bayes_prune.yaml", "60b_bayes_rank.yaml", "60c_bayes_widen.yaml"))
    for x in (a, b, c):
        p = x.params
        assert p["contender_update"] == "bayes" and p["pick_score"] == "info" and p["net_strikes"] is False
        assert p["test_kinds"] == ["yes/no", "category"] and p["bayes_reruns"] == 10 and p["bayes_settle"] == 0.9
        assert p["n_tests"] == 9 and p["contender_k"] == 5 and x.max_rounds == 5
        assert p["bayes_weaken"] == 0.7 and p["bayes_rule_out"] == 0.05
    assert a.params["bayes_prune"] == 0.05 and b.params["bayes_prune"] == 0 and c.params["bayes_prune"] == 0.05
    assert a.params["contender_none"] is False and b.params["contender_none"] is False
    assert c.params["contender_none"] is True and c.params["contender_widen"] == "bayes"
    assert a.params["contender_widen"] is False and c.params["bayes_widen_at"] == 0.5 and c.params["bayes_widen_k"] == 5
    assert len({a.tag, b.tag, c.tag}) == 3


@pytest.mark.parametrize("extra", [{"bayes_prune": 0.05, "contender_none": False}, {"bayes_prune": 0, "contender_none": False},
                                   {"bayes_prune": 0.05, "contender_none": True, "contender_widen": "bayes"}])
async def test_the_loop_runs_offline(extra):
    from sheldon import smoke  # noqa: PLC0415

    summary = await smoke.run("staged", params={
        "denoise": True, "reject": True, "contenders": True, "contender_kinds": 4, "expect_grades": True,
        "contender_set": True, "atomic_tests": True, "n_tests": 9, "contender_k": 5,
        "test_kinds": ["yes/no", "category"], "contender_update": "bayes", "pick_score": "info", **extra})
    assert summary["errors"] == 0 and summary["n"] == 3


# ---- rule_judge ----

from sheldon.methods.sheldon import rule_judge  # noqa: E402
from sheldon.methods.sheldon.schemas import RuleJudgeDialsOut, RuleJudgeRewriteOut  # noqa: E402


def _judged(mode="dials"):
    run = _bay(rule_judge=mode)
    ids, rules = _four(run)
    t = _test(run, rules)
    run.state.observations[t.observation].limits = "Does not show that this is the target; 11 of 11,022 items do the same."
    return run, ids, t


def test_rule_judge_needs_bayes_and_a_known_mode():
    with pytest.raises(ValueError, match="rule_judge without"):
        _bay(rule_judge="dials", contender_update="strikes", pick_score="removal")
    with pytest.raises(ValueError, match="rewrite, dials or row"):
        _bay(rule_judge="sometimes")


def test_dials_none_none_leaves_the_chances_and_half_halves_the_push():
    run, ids, t = _judged()
    before = bayes.chances(run)
    out = RuleJudgeDialsOut(tests=[{"test": t.id, "for_side": "none", "against_side": "none",
                                    "quote": "11 of 11,022 items do the same", "because": "common"}])
    assert rule_judge.apply_judge(run, out, [t]) == [t.id]
    assert set(bayes.chances(run).values()) == {0.25}
    t.dial_for, t.dial_against = 1.0, 0.0  # only gains
    ch = bayes.chances(run)
    assert ch[ids["A"]] == pytest.approx(ch[ids["B"]]) and ch[ids["tomato"]] > ch[ids["C"]] > ch[ids["A"]]
    t.dial_for, t.dial_against = 0.0, 1.0  # only drops
    ch = bayes.chances(run)
    assert ch[ids["tomato"]] == pytest.approx(ch[ids["C"]]) and ch[ids["A"]] < 0.25 < ch[ids["tomato"]]
    t.dial_for, t.dial_against = 0.5, 0.5
    full = math.log(before[ids["tomato"]] / before[ids["A"]])
    half = bayes.chances(run)
    assert math.log(half[ids["tomato"]] / half[ids["A"]]) == pytest.approx(full / 2)


def test_an_uncited_change_is_ignored():
    run, ids, t = _judged()
    out = RuleJudgeDialsOut(tests=[{"test": t.id, "for_side": "none", "against_side": "none",
                                    "quote": "words the check never wrote", "because": "x"}])
    assert rule_judge.apply_judge(run, out, [t]) == []
    assert t.dial_for == 1.0 and t.judge["applied"] is False


def test_rewrite_can_flip_a_candidate():
    run, ids, t = _judged("rewrite")
    before = bayes.chances(run)
    flipped = [{"id": "r1", "rule_out": [ids["tomato"], ids["B"]], "weaken": []},
               {"id": "r2", "rule_out": [ids["A"]], "weaken": [ids["C"]]}]
    out = RuleJudgeRewriteOut(tests=[{"test": t.id, "rules": flipped, "quote": "Does not show that this is the target",
                                      "because": "the answer points to A"}])
    assert rule_judge.apply_judge(run, out, [t]) == [t.id]
    after = bayes.chances(run)
    assert after[ids["A"]] > before[ids["A"]] and after[ids["tomato"]] < before[ids["tomato"]]
    assert "judge rewrote the rules" in run.state.render_atests()
    same = RuleJudgeRewriteOut(tests=[{"test": t.id, "rules": [{"id": r["id"], "rule_out": r["rule_out"],
                                                                "weaken": r["weaken"]} for r in t.rules]}])
    run2, _, t2 = _judged("rewrite")
    assert rule_judge.apply_judge(run2, same, [t2]) == [] and not t2.judged_rules


def test_the_judge_form_is_checked_once():
    run, ids, t = _judged("rewrite")
    step = rule_judge.judge_step(run, [t])
    assert "no entry for" in step.require(RuleJudgeRewriteOut(tests=[]))
    assert step.require(RuleJudgeRewriteOut(tests=[])) is None
    run2, ids2, t2 = _judged("rewrite")
    step2 = rule_judge.judge_step(run2, [t2])
    assert "must list every one" in step2.require(RuleJudgeRewriteOut(tests=[{"test": t2.id, "rules": [{"id": "r1"}]}]))
    run3, ids3, t3 = _judged("rewrite")
    bad = RuleJudgeRewriteOut(tests=[{"test": t3.id, "rules": [{"id": "r1", "rule_out": ["h99"]}, {"id": "r2"}]}])
    assert "not candidates" in rule_judge.judge_step(run3, [t3]).require(bad)


def test_artifacts_and_judged_tests_are_not_sent_and_the_prompt_hides_the_chances():
    run, ids, t = _judged()
    art = _test(run, [{"when": "yes", "rule_out": [ids["A"]]}, {"when": "no", "rule_out": [ids["B"]]}], q="art?", r=0.0)
    assert rule_judge.pending(run) == [t]
    t.judge = {"mode": "dials", "applied": False}
    assert rule_judge.pending(run) == [] and art not in rule_judge.pending(run)
    t.judge = {}
    p = render("rule_judge", **rule_judge.judge_step(run, [t]).context)
    assert "chance" not in p.user and "Does not show that this is the target" in p.user
    assert "The rules do not fit the test" in p.system and "set both sides to none" in p.system
    rw, _, trw = _judged("rewrite")
    assert "write its rules again" in render("rule_judge", **rule_judge.judge_step(rw, [trw]).context).system


def test_judge_state_round_trip():
    run, ids, t = _judged("rewrite")
    t.judged_rules, t.judge, t.dial_for, t.checks = [{"id": "r1", "when": "yes", "rule_out": [], "weaken": []}], \
        {"mode": "rewrite", "applied": True}, 0.5, [{"check": "base rate", "result": "11 of 11,022"}]
    t2 = State.restore(run.state.snapshot()).atests[t.id]
    assert (t2.judged_rules, t2.judge, t2.dial_for, t2.checks) == (t.judged_rules, t.judge, 0.5, t.checks)


@pytest.mark.parametrize("mode", ["rewrite", "dials"])
async def test_the_judge_loop_runs_offline(mode):
    from sheldon import smoke  # noqa: PLC0415

    summary = await smoke.run("staged", params={
        "denoise": True, "reject": True, "contenders": True, "contender_kinds": 4, "expect_grades": True,
        "contender_set": True, "atomic_tests": True, "n_tests": 9, "contender_k": 5, "contender_none": False,
        "test_kinds": ["yes/no", "category"], "contender_update": "bayes", "pick_score": "info",
        "bayes_prune": 0.05, "rule_judge": mode})
    assert summary["errors"] == 0 and summary["n"] == 3


def test_configs_60d_60e():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = ROOT / "configs/biomysterybench"
    a = Config.load(root / "60a_bayes_prune.yaml")
    d, e = Config.load(root / "60d_bayes_judge_rewrite.yaml"), Config.load(root / "60e_bayes_judge_dials.yaml")
    assert d.params["rule_judge"] == "rewrite" and e.params["rule_judge"] == "dials"
    for x in (d, e):
        rest = {k: v for k, v in x.params.items() if k != "rule_judge"}
        assert rest == a.params and x.tag != a.tag


# ---- finalize: contenders, judge_reasoning ----

from sheldon.methods.sheldon import final_contenders as fc  # noqa: E402
from sheldon.methods.sheldon import stages  # noqa: E402
from sheldon.methods.stage import Prompt  # noqa: E402


def _final_run(**extra):
    run = _bay(finalize="contenders", **extra)
    ids, rules = _four(run)
    t = _test(run, rules, measures=WORDS[0])
    o = run.state.observations[t.observation]
    o.tier, o.denoised, o.limits = "robust", "held as stated", "does not show the target"
    t.reruns, t.agree = [{"variant": "v", "value": "1", "rule": "r1"}] * 10, 10
    return run, ids, t


def test_finalize_contenders_needs_bayes():
    with pytest.raises(ValueError, match="finalize: contenders without"):
        _bay(finalize="contenders", contender_update="strikes", pick_score="removal")


def test_candidates_are_ordered_by_chance_with_percentages():
    run, ids, _ = _final_run()
    text = fc.candidates_text(run)
    order = [line.split("] ")[1].split(" —")[0] for line in text.splitlines() if line[:2].rstrip(".").isdigit()]
    assert order[0] == "tomato" and order[-1] in ("A", "B") and "53.3%" in text and "Removed: (none)" in text


def test_tests_block_shows_check_judge_none_and_chances():
    run, ids, t = _final_run()
    text = fc.tests_text(run)
    assert "### Round" in text and f"[{t.id}]" in text and "Rules as written (r1 fired)" in text
    assert "Check: robust; reruns: 10 of 10 agree" in text and "What held: held as stated" in text
    assert "Does not establish: does not show the target" in text and "Judge: none" in text
    assert "tomato ×" in text and "After round" in text


def test_judge_without_reasoning_prints_none_and_a_rewrite_shows_its_table():
    run, ids, t = _final_run(rule_judge="rewrite")
    t.judge = {"mode": "rewrite", "applied": True, "quote": "does not show the target", "because": "b",
               "rules": [{"id": "r1", "when": "yes", "rule_out": [], "weaken": []},
                         {"id": "r2", "when": "no", "rule_out": [], "weaken": []}]}
    t.judged_rules = t.judge["rules"]
    text = fc.tests_text(run)
    assert "reasoning: none" in text and "Rules it returned:" in text and "removes and weakens nothing" in text
    t.judge["reasoning"] = "the answer is common"
    assert "reasoning: the answer is common" in fc.tests_text(run)


def test_the_final_prompt_has_the_new_sections_and_none_of_the_old():
    run, ids, t = _final_run()
    run.task.question = "## Question\nWhich fruit?\n## Data\nfiles\n## Rules\nno lookups"
    ctx = dict(task=run.task.question, answer_hint="one name", candidates=fc.candidates_text(run),
               tests=fc.tests_text(run), retrievals="", judge="")
    p = render("finalize_contenders", **ctx)
    assert "Candidates, most likely first" in p.user and "Tests, in the order they were run" in p.user
    assert "most likely first after all the analysis" in p.system and "`reason`" in p.system
    assert "PlanOut" not in p.user and "The answer must contain" not in p.user and "best first" not in p.user
    base = Prompt(system="s", user="u")
    assert ct.extend(run, "finalize", base).user == "u"
    assert denoise.extend(run, "finalize", base).user == "u"
    from sheldon.methods.sheldon import reject  # noqa: PLC0415
    assert reject.extend(run, "finalize", base).user == "u"


def test_finalize_ranked_is_untouched():
    run = _bay()
    _four(run)
    assert ct.block(run, "finalize").startswith("## Contenders")
    assert "contenders" in stages.FINALIZE_MODES and "ranked" in stages.FINALIZE_MODES


def test_judge_reasoning_switch():
    from sheldon.methods.sheldon.schemas import RuleJudgeRewriteOutR  # noqa: PLC0415

    off, _, t_off = _judged("rewrite")
    step = rule_judge.judge_step(off, [t_off])
    assert step.schema is RuleJudgeRewriteOut and "`reasoning`" not in render("rule_judge", **step.context).system
    on = _bay(rule_judge="rewrite", judge_reasoning=True)
    ids, rules = _four(on)
    t = _test(on, rules)
    on.state.observations[t.observation].limits = "Does not show that this is the target"
    step = rule_judge.judge_step(on, [t])
    assert step.schema is RuleJudgeRewriteOutR and "`reasoning`" in render("rule_judge", **step.context).system
    out = RuleJudgeRewriteOutR(tests=[{"test": t.id, "rules": [{"id": "r1"}, {"id": "r2"}], "reasoning": "why",
                                       "quote": "Does not show that this is the target", "because": "b"}])
    rule_judge.apply_judge(on, out, [t])
    assert t.judge["reasoning"] == "why"


async def test_the_final_contenders_loop_runs_offline():
    from sheldon import smoke  # noqa: PLC0415

    summary = await smoke.run("staged", params={
        "denoise": True, "reject": True, "contenders": True, "contender_kinds": 4, "expect_grades": True,
        "contender_set": True, "atomic_tests": True, "n_tests": 9, "contender_k": 5, "contender_none": False,
        "test_kinds": ["yes/no", "category"], "contender_update": "bayes", "pick_score": "info",
        "bayes_prune": 0.05, "rule_judge": "rewrite", "judge_reasoning": True, "finalize": "contenders"})
    assert summary["errors"] == 0 and summary["n"] == 3


def test_config_61():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = ROOT / "configs/biomysterybench"
    d, c61 = Config.load(root / "60d_bayes_judge_rewrite.yaml"), Config.load(root / "61_finalize_contenders.yaml")
    assert c61.params["finalize"] == "contenders" and c61.params["judge_reasoning"] is True
    assert c61.params["bayes_score"] == "row" and c61.params["rule_judge"] == "row"
    rest = {k: v for k, v in c61.params.items() if k not in ("finalize", "judge_reasoning", "bayes_score", "rule_judge")}
    assert rest == {k: v for k, v in d.params.items() if k not in ("finalize", "rule_judge")} and c61.tag != d.tag


# ---- bayes_score: row, rule_judge: row ----

def _row_run(**extra):
    run = _bay(bayes_score="row", **extra)
    ids, rules = _four(run)
    return run, ids, rules


def test_row_scoring_uses_only_the_row_that_came_up():
    run, ids, rules = _row_run()
    _test(run, rules)  # r1 (yes) rules out A and B; r2 would hit tomato and C
    ch = bayes.chances(run)
    assert ch[ids["tomato"]] == pytest.approx(ch[ids["C"]])  # C is hit only under r2, which did not come up
    assert ch[ids["tomato"]] / ch[ids["A"]] == pytest.approx(1 / 0.05)
    off = _bay()
    oids, orules = _four(off)
    _test(off, orules)
    assert bayes.chances(off)[oids["tomato"]] > bayes.chances(off)[oids["C"]]  # share scoring unchanged


def test_row_scoring_softens_by_reliability():
    run, ids, rules = _row_run()
    _test(run, [{"when": "yes", "weaken": [ids["A"]]}, {"when": "no", "weaken": [ids["tomato"]]}], r=0.5)
    ch = bayes.chances(run)
    assert ch[ids["tomato"]] / ch[ids["A"]] == pytest.approx(1 / (0.5 * 0.35 + 0.5))  # default bayes_weaken 0.35


def test_row_judge_keep_edit_neutral_and_unquoted():
    from sheldon.methods.sheldon.schemas import RuleJudgeRowOut  # noqa: PLC0415

    with pytest.raises(ValueError, match="rule_judge: row without bayes_score: row"):
        _bay(rule_judge="row")
    run, ids, rules = _row_run(rule_judge="row", judge_reasoning=True)
    t = _test(run, rules)
    run.state.observations[t.observation].limits = "the drop is not specific to any candidate"
    step = rule_judge.judge_step(run, [t])
    p = render("rule_judge", **step.context)
    assert "Row for this answer" in p.user and "0.05: " in p.user and "Rules:" not in p.user
    assert "0.7 = push its odds down" in p.system and "every candidate 1" in p.system
    neutral = RuleJudgeRowOut(tests=[{"test": t.id, "verdict": "edit", "row": [],
                                      "quote": "not specific to any candidate", "because": "says nothing"}])
    assert rule_judge.apply_judge(run, neutral, [t]) == [t.id] and t.judge["neutral"]
    assert set(bayes.chances(run).values()) == {0.25}
    run2, ids2, rules2 = _row_run(rule_judge="row")
    t2 = _test(run2, rules2)
    run2.state.observations[t2.observation].limits = "the drop is not specific to any candidate"
    edit = RuleJudgeRowOut(tests=[{"test": t2.id, "verdict": "edit", "quote": "not specific to any candidate",
                                   "row": [{"candidate": ids2["tomato"], "weight": 0}, {"candidate": ids2["C"], "weight": 0.66}]}])
    rule_judge.apply_judge(run2, edit, [t2])
    assert t2.judged_row[ids2["tomato"]] == 0.05 and t2.judged_row[ids2["C"]] == 0.7 and t2.judged_row[ids2["A"]] == 1.0
    ch = bayes.chances(run2)
    assert ch[ids2["A"]] > ch[ids2["C"]] > ch[ids2["tomato"]]
    run3, ids3, rules3 = _row_run(rule_judge="row")
    t3 = _test(run3, rules3)
    bad = RuleJudgeRowOut(tests=[{"test": t3.id, "verdict": "edit", "row": [], "quote": "words not in the notes"}])
    assert rule_judge.apply_judge(run3, bad, [t3]) == [] and not t3.judged_row
    keep = RuleJudgeRowOut(tests=[{"test": t3.id, "verdict": "keep"}])
    t3.judge = {}
    rule_judge.apply_judge(run3, keep, [t3])
    assert t3.judge["verdict"] == "keep" and not t3.judged_row


def test_finalize_shows_the_row_used_and_the_row_judge():
    run, ids, rules = _row_run(rule_judge="row", finalize="contenders")
    t = _test(run, rules)
    t.judge = {"mode": "row", "verdict": "edit", "applied": True, "neutral": True, "quote": "q", "because": "b",
               "reasoning": "r"}
    t.judged_row = {h.id: 1.0 for h in ct._live(run)}
    text = fc.tests_text(run)
    assert "Row used for this answer (the judge" in text and "edited the row to neutral" in text
    ctx = dict(task="T", answer_hint="h", candidates=fc.candidates_text(run), tests=text, retrievals="", judge="row",
               judge_scale="1 leaves a candidate's odds as they are, 0.7 pushes them down, 0.05 pushes them down severely")
    sysp = render("finalize_contenders", **ctx).system
    assert "Adhere to these chances" in sysp and "final authority" in sysp and "0.05 pushes them down severely" in sysp
    none = render("finalize_contenders", **(ctx | {"judge": ""})).system
    assert "About the judge" not in none and "Adhere to these chances" in none


async def test_the_61_loop_runs_offline():
    from sheldon import smoke  # noqa: PLC0415

    summary = await smoke.run("staged", params={
        "denoise": True, "reject": True, "contenders": True, "contender_kinds": 4, "expect_grades": True,
        "contender_set": True, "atomic_tests": True, "n_tests": 9, "contender_k": 5, "contender_none": False,
        "test_kinds": ["yes/no", "category"], "contender_update": "bayes", "pick_score": "info",
        "bayes_prune": 0.05, "rule_judge": "row", "bayes_score": "row", "judge_reasoning": True,
        "finalize": "contenders"})
    assert summary["errors"] == 0 and summary["n"] == 3


def test_the_writer_is_told_to_write_rows_for_a_direct_read():
    run, _, _ = _row_run()
    sysp = render("tests", **at.tests_step(run).context).system
    assert "Each rule is read on its own" in sysp and "including an answer that only a few pieces predict" in sysp
    assert "automatically strengthens the rest" in sysp
    old = _bay()
    _four(old)
    assert "Each rule is read on its own" not in render("tests", **at.tests_step(old).context).system


def test_a_confirming_row_written_for_a_direct_read_gives_credit():
    run, ids, _ = _row_run()
    # "yes" would rule out tomato; "no" (came up) fits tomato best, so it weakens the rest
    _test(run, [{"when": "yes", "rule_out": [ids["tomato"]]}, {"when": "no", "weaken": [ids["A"], ids["B"], ids["C"]]}],
          fired="r2", answer="no")
    ch = bayes.chances(run)
    assert ch[ids["tomato"]] / ch[ids["A"]] == pytest.approx(1 / 0.35)  # default bayes_weaken


def test_a_test_judged_under_another_mode_is_judged_again():
    run, ids, rules = _row_run(rule_judge="row")
    t = _test(run, rules)
    t.judge = {"mode": "rewrite", "applied": True}
    assert rule_judge.pending(run) == [t]
    t.judge = {"mode": "row", "verdict": "keep"}
    assert rule_judge.pending(run) == []


# ---- 62a / 62b: conservative, capped judge; whole-table row ----

def test_62a_judge_values_and_cap_and_neutral():
    from sheldon.methods.sheldon.schemas import RuleJudgeRowCappedOut  # noqa: PLC0415

    run, ids, rules = _row_run(rule_judge="row", judge_values=[1, 0.7], judge_cap=0.25)
    t = _test(run, rules)  # yes row: A, B at 0.05 (written), tomato and C at 1
    run.state.observations[t.observation].limits = "the drop is not specific to any candidate"
    step = rule_judge.judge_step(run, [t])
    assert step.schema is RuleJudgeRowCappedOut
    sysp = render("rule_judge", **step.context).system
    assert "No other values" in sysp and "at most 25%" in sysp and "`verdict: neutral`" in sysp
    out = RuleJudgeRowCappedOut(tests=[{"test": t.id, "verdict": "edit", "quote": "not specific to any candidate",
                                        "row": [{"candidate": ids["tomato"], "weight": 0.05}, {"candidate": ids["A"], "weight": 1}]}])
    rule_judge.apply_judge(run, out, [t])
    assert t.judged_row[ids["tomato"]] == pytest.approx(0.75)  # 0.05 not allowed -> 0.7, capped at 1 - 25%
    assert t.judged_row[ids["A"]] == pytest.approx(0.0625)  # 0.05 written, raise capped at +25%
    assert t.judged_row[ids["C"]] == 1.0 and t.judge["clipped"]
    run2, ids2, rules2 = _row_run(rule_judge="row", judge_values=[1, 0.7], judge_cap=0.25)
    t2 = _test(run2, rules2)
    run2.state.observations[t2.observation].limits = "the drop is not specific to any candidate"
    neu = RuleJudgeRowCappedOut(tests=[{"test": t2.id, "verdict": "neutral", "quote": "not specific to any candidate"}])
    rule_judge.apply_judge(run2, neu, [t2])
    assert set(bayes.chances(run2).values()) == {0.25}  # neutral is never capped


def test_62a_writer_is_conservative():
    run = _bay(bayes_score="row", writer_conservative=True)
    _four(run)
    sysp = render("tests", **at.tests_step(run).context).system
    assert "Update conservatively" in sysp and "Use it sparingly" in sysp
    assert "including an answer that only a few pieces predict" not in sysp


def test_62b_share_row_matches_share_when_kept_and_caps_edits():
    from sheldon.methods.sheldon.schemas import RuleJudgeRowCappedOut  # noqa: PLC0415

    a = _bay()
    ida, ra = _four(a)
    _test(a, ra)
    b = _bay(bayes_score="share_row", rule_judge="row", judge_cap=0.25)
    idb, rb = _four(b)
    t = _test(b, rb)
    ca, cb = bayes.chances(a), bayes.chances(b)
    assert all(ca[ida[n]] == pytest.approx(cb[idb[n]]) for n in ida)  # kept row = 60d's share scoring
    row = bayes.given_row(b, t, list(idb.values()))
    assert row[idb["tomato"]] == 1.0 and 0 < row[idb["A"]] < row[idb["C"]] < 1
    b.state.observations[t.observation].limits = "the drop is not specific to any candidate"
    step = rule_judge.judge_step(b, [t])
    u = render("rule_judge", **step.context)
    assert "The table it was computed from" in u.user and "compared with the best-fitting candidate" in u.system
    out = RuleJudgeRowCappedOut(tests=[{"test": t.id, "verdict": "edit", "quote": "not specific to any candidate",
                                        "row": [{"candidate": idb["C"], "weight": 0.1}]}])
    rule_judge.apply_judge(b, out, [t])
    assert t.judged_row[idb["C"]] == pytest.approx(row[idb["C"]] * 0.75)
    assert t.judged_row[idb["A"]] == pytest.approx(row[idb["A"]])  # unlisted keeps its number


def test_configs_62():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = ROOT / "configs/biomysterybench"
    a, b = Config.load(root / "62a_row_conservative_capped.yaml"), Config.load(root / "62b_share_row_capped.yaml")
    assert a.params["writer_conservative"] and a.params["judge_values"] == [1, 0.7] and a.params["judge_cap"] == 0.25
    assert a.params["bayes_score"] == "row" and b.params["bayes_score"] == "share_row" and b.params["judge_cap"] == 0.25
    assert a.params["rule_judge"] == b.params["rule_judge"] == "row" and a.params["finalize"] == "contenders"
    assert len({a.tag, b.tag}) == 2
