"""CL-2 version 5: score tests (`score_tests`), the two-method floors, and guessed rows out of the chances."""

from __future__ import annotations

import math
from types import SimpleNamespace

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes, denoise, score_tests
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import AtomicScoreResultOut, AtomicTestsScoredOut
from tests.test_bayes import _bay
from tests.test_contenders import _list

ROW = dict(bayes_score="row", bayes_weaken=0.7, bayes_rule_out=0.05)
V5 = dict(score_tests=True, test_links=True, denoise_code_check=True, bayes_fixed_r=1.0, link_expected_floor=1.0,
          score_floor_one=0.3, score_floor_two=0.02, **ROW)


def _printed(text):
    return SimpleNamespace(id="R1", result=SimpleNamespace(render=lambda limit=0: text))


def _scored(run, measures, scores, better="lower", printed=None):
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": f"score by {measures}?", "method": f"m {measures}", "measures": measures,
        "scores_group": "fruit", "better": better}]))
    t = run.state.atests[tid]
    t.status = "picked"
    text = printed if printed is not None else "\n".join(f"{p} {v}" for p, v in scores.items())
    out = AtomicScoreResultOut(answer="scored", rule="scored", finding=text,
                               scores=[{"candidate": p, "score": v} for p, v in scores.items()])
    at.apply_answer(run, t, out, [_printed(text)])
    return t


def test_row_is_one_at_the_best_and_falls_with_robust_distance():
    row = score_tests.row_from_scores({"a": 0.0, "b": 10.0, "c": 11.0, "d": 12.0}, "lower")
    assert row["a"] == 1.0 and row["d"] < row["c"] < row["b"] < 0.01
    assert score_tests.row_from_scores({"a": 3.0, "b": 3.0}, "higher") == {"a": 1.0, "b": 1.0}


def test_a_score_test_is_written_without_rules_and_picked_first():
    run = _bay(**V5)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "fit of each?", "method": "m", "measures": "fit", "scores_group": "fruit", "better": "higher"}]))
    t = run.state.atests[tid]
    assert t.rules == [] and t.score_group == "fruit" and t.link == "computed"
    need = at._need_tests(run)(AtomicTestsScoredOut(tests=[{"question": "q", "method": "m", "scores_group": "fruit"}]))
    assert need and "`better`" in need
    [first] = at.pick(run, 1)
    assert first.id == tid
    step = at.run_step(run, first)
    assert step.schema is AtomicScoreResultOut
    text = render("test_run", **step.context).system + render("test_run", **step.context).user
    assert all(f"{i}: {s}" in text for s, i in ids.items()) and "scores" in text


def test_one_method_drops_a_piece_at_most_to_the_one_method_floor():
    run = _bay(**V5)
    ids = _list(run, ["a", "b", "c", "d"], group="fruit")
    _scored(run, "fit", {ids["a"]: 0, ids["b"]: 50, ids["c"]: 51, ids["d"]: 52})
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert math.isclose(ch[ids["b"]] / ch[ids["a"]], 0.3)


def test_two_methods_must_agree_before_a_strong_drop():
    run = _bay(**V5)
    ids = _list(run, ["a", "b", "c", "d", "e", "f"], group="fruit")
    _scored(run, "fit", {ids["a"]: 0, ids["b"]: 50, ids["c"]: 51, ids["d"]: 52, ids["e"]: 53, ids["f"]: 54})
    _scored(run, "conflicts", {ids["a"]: 0, ids["b"]: 0, ids["c"]: 40, ids["d"]: 1, ids["e"]: 2, ids["f"]: 1})
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert math.isclose(ch[ids["b"]], ch[ids["a"]])  # the second method keeps b at the best
    assert math.isclose(ch[ids["c"]] / ch[ids["a"]], 0.02)  # both methods put c far below the best


def test_a_name_test_keeps_the_named_piece_and_lists_a_new_name():
    from sheldon.methods.sheldon.schemas import AtomicResultOut

    run = _bay(**V5)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    made = at.apply_tests(run, AtomicTestsScoredOut(tests=[
        {"question": "which fits?", "method": "m1", "measures": "fit", "names_candidate": "fruit"},
        {"question": "which else?", "method": "m2", "measures": "other", "names_candidate": "fruit"}]))
    t1, t2 = (run.state.atests[x] for x in made)
    assert t1.better == "name" and at.run_step(run, t1).context["which"] is True
    for t, said in ((t1, "b"), (t2, "kiwi")):
        t.status = "picked"
        at.apply_answer(run, t, AtomicResultOut(answer=said, rule="found", finding=f"printed {said}"),
                        [_printed(f"printed {said}")])
    new = next(h for h in run.state.pieces("fruit") if h.subject == "kiwi")
    assert t1.score_row[ids["b"]] == 1.0 and t1.score_row[ids["a"]] == 0.0
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert math.isclose(ch[ids["a"]] / ch[ids["b"]], 0.02)  # both name tests put a down
    assert math.isclose(ch[new.id], ch[ids["b"]])  # each is kept by one method


def test_a_score_the_commands_did_not_print_is_dropped():
    run = _bay(**V5)
    ids = _list(run, ["a", "b", "c"], group="fruit")
    t = _scored(run, "fit", {ids["a"]: 1.5, ids["b"]: 9.25, ids["c"]: 7.0}, printed="a 1.5\nb 9.25")
    assert set(t.scores) == {ids["a"], ids["b"]}


def test_an_expected_rule_test_moves_no_chance():
    from tests.test_bayes import _four
    from tests.test_cl2_v4 import _linked, _ran

    run = _bay(**V5)
    ids, rules = _four(run)
    [t] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "expected"})
    _ran(run, t, "r1")
    assert len(set(round(v, 9) for v in bayes.chances(run).values())) == 1


def test_the_writer_is_told_about_score_tests_only_when_on():
    base = dict(situation="s", n=3, k=2, pieces="p", tests="t", observations="o", survive=False, guidance=False,
                kinds=("yes/no",), all_kinds=False, net=True, info=True, rows=True, links=True, presence=False)
    assert "scores_group" in render("tests", **base, scores=True).system
    assert "scores_group" not in render("tests", **base, scores=False).system


def test_a_piece_far_below_the_leader_goes_dormant_and_comes_back():
    run = _bay(bayes_dormant=0.05, bayes_revive=0.1, **V5)
    ids = _list(run, ["a", "b", "c", "d", "e", "f"], group="fruit")
    _scored(run, "fit", {ids["a"]: 0, ids["b"]: 50, ids["c"]: 51, ids["d"]: 52, ids["e"]: 53, ids["f"]: 54})
    _scored(run, "conflicts", {ids["a"]: 0, ids["b"]: 0, ids["c"]: 40, ids["d"]: 1, ids["e"]: 2, ids["f"]: 1})
    denoise.code_check(run)
    out = bayes.rebalance(run)
    c = run.state.hypotheses[ids["c"]]
    assert ids["c"] in out["dormant"] and c not in at.ct._live(run, "fruit")
    assert ids["c"] in bayes.chances(run)  # a dormant piece keeps its chance
    from sheldon.methods.sheldon.schemas import AtomicResultOut

    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[
        {"question": "which?", "method": "m3", "measures": "third", "names_candidate": "fruit"}]))
    t = run.state.atests[tid]
    t.status = "picked"
    at.apply_answer(run, t, AtomicResultOut(answer="c", rule="found", finding="c"), [_printed("c")])
    assert c in at.ct._live(run, "fruit") and t.score_row[ids["c"]] == 1.0


def test_sum_combination_lets_agreeing_methods_add_and_ignores_a_flat_method():
    run = _bay(score_combine="sum", **V5)
    ids = _list(run, ["a", "b", "c", "d", "e", "f"], group="fruit")
    far = {ids["a"]: 0, ids["b"]: 50, ids["c"]: 51, ids["d"]: 52, ids["e"]: 53, ids["f"]: 54}
    _scored(run, "fit", far)
    _scored(run, "conflicts", far)
    _scored(run, "flat", {p: 7 for p in far})
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert math.isclose(ch[ids["b"]] / ch[ids["a"]], 0.3 * 0.3)


def test_a_name_answer_matches_the_first_piece_it_names_and_keeps_duplicates():
    from sheldon.methods.sheldon.schemas import AtomicResultOut

    run = _bay(**V5)
    ids = _list(run, ["Sample_13", "Sample_11", "Sample_02"], group="fruit")
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[
        {"question": "which?", "method": "m", "measures": "fit", "names_candidate": "fruit"}]))
    t = run.state.atests[tid]
    t.status = "picked"
    said = "Sample_13. It has the fewest conflicts; the next lowest is Sample_11 with 24."
    at.apply_answer(run, t, AtomicResultOut(answer=said, rule="found", finding=said), [_printed(said)])
    assert t.score_row[ids["Sample_13"]] == 1.0 and t.score_row[ids["Sample_11"]] == 0.0


def test_outlier_rows_credit_only_clear_outliers_and_unscored_pieces_count_as_typical():
    from sheldon.methods.sheldon.score_tests import outlier_row

    flat = {f"p{i}": 0.6 + 0.01 * (i % 5) for i in range(30)}
    assert set(outlier_row(flat, "higher").values()) == {1.0}  # the best of noise is not an outlier
    peak = dict(flat, p0=2.0)
    row = outlier_row(peak, "higher")
    assert row["p0"] == 1.0 and row["p1"] == 0.0
    run = _bay(score_combine="sum", score_row="outlier", **V5)
    ids = _list(run, [f"s{i}" for i in range(8)], group="fruit")
    scores = {ids[f"s{i}"]: 10.0 + (i % 3) * 0.1 for i in range(1, 7)}
    scores[ids["s0"]] = 0.0  # s7 is not scored
    _scored(run, "conflicts", scores, better="lower")
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert math.isclose(ch[ids["s1"]] / ch[ids["s0"]], 0.3)
    assert math.isclose(ch[ids["s7"]], ch[ids["s1"]])


def test_pick_fill_runs_tests_that_move_no_chance_and_the_writer_is_asked_for_score_tests():
    from tests.test_bayes import _four
    from sheldon.methods.sheldon.schemas import AtomicTestsScoredOut as Out

    run = _bay(pick_fill=True, pick_score="edges", **V5)
    ids, rules = _four(run)
    at.apply_tests(run, Out(tests=[{"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "expected"}]))
    assert len(at.pick(run, 2)) == 1
    need = at._need_tests(run)(Out(tests=[{"question": "q2?", "method": "m2", "rules": rules, "measures": "y"}]))
    assert need and "no score test" in need


def test_row_uncovered_median_gives_a_piece_no_rule_names_the_typical_number():
    from tests.test_bayes import _four, _test

    for mode, expect_equal in (("keep", True), ("median", False)):
        run = _bay(row_uncovered=mode, **ROW)
        ids, _ = _four(run)
        _test(run, [{"when": "yes", "rule_out": [ids["A"]]}, {"when": "no", "rule_out": [ids["tomato"]]}])
        ch = bayes.chances(run)
        assert ch[ids["C"]] == ch[ids["B"]]
        assert (abs(ch[ids["C"]] - ch[ids["tomato"]]) < 1e-12) is expect_equal
        if not expect_equal:
            assert ch[ids["A"]] < ch[ids["C"]] < ch[ids["tomato"]]
            assert abs(ch[ids["C"]] / ch[ids["tomato"]] - math.sqrt(0.05)) < 1e-9


def test_name_ranking_ties_the_live_pieces_in_the_top_and_counts_name_tests_once():
    from sheldon.methods.sheldon.schemas import AtomicNameResultOut

    run = _bay(name_ranking=True, score_combine="sum", **V5)
    ids = _list(run, ["a", "b", "c", "d"], group="fruit")
    made = at.apply_tests(run, AtomicTestsScoredOut(tests=[
        {"question": "which fits?", "method": "m1", "measures": "fit", "names_candidate": "fruit"},
        {"question": "which fits after a filter?", "method": "m2", "measures": "fit filtered",
         "names_candidate": "fruit"}]))
    t1, t2 = (run.state.atests[x] for x in made)
    step = at.run_step(run, t1)
    assert step.context["ranking"] is True
    for t in (t1, t2):
        t.status = "picked"
        out = AtomicNameResultOut(answer="b", rule="found", finding="b 0.35, kiwi 0.36, c 0.37",
                                  ranking=[{"name": "b", "value": 0.35}, {"name": "kiwi", "value": 0.36},
                                           {"name": "c", "value": 0.37}])
        at.apply_answer(run, t, out, [_printed("b 0.35 kiwi 0.36 c 0.37")])
    assert t1.score_row[ids["b"]] == 1.0 and t1.score_row[ids["c"]] == 1.0 and t1.score_row[ids["a"]] == 0.0
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert math.isclose(ch[ids["b"]], ch[ids["c"]])
    assert math.isclose(ch[ids["a"]] / ch[ids["b"]], 0.3)  # two name tests, one method


def test_piece_dedupe_lists_one_piece_per_value():
    from sheldon.methods.sheldon import contenders as ct

    run = _bay(piece_dedupe=True, **V5)
    ids = _list(run, ["Sample_13", "Sample_05"], group="fruit")
    assert ct._piece(run, "fruit", "the mother is sample 13", "sample_13", "value", False, "") is None
    assert len([h for h in run.state.pieces("fruit") if ct._norm(h.subject) == "sample 13"]) == 1
    assert ct._piece(run, "fruit", "a third", "Sample_02", "value", False, "") is not None
    assert ids


def test_expected_rater_keeps_the_entries_both_raters_share_and_marks_the_test_agreed():
    from tests.test_bayes import _four
    from sheldon.methods.sheldon.schemas import ExpectedRaterOut

    run = _bay(expected_rater=True, link_agreed_rule_out=0.3, **V5)
    ids, rules = _four(run)
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[
        {"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "expected"}]))
    t = run.state.atests[tid]
    assert bayes.test_weights(run, t)[2] == 1.0  # expected: neutral
    step = at.rater_step(run, [t])
    assert "tomato" in step.context["pieces"] and ids["A"] not in step.context["tests"]
    at.apply_rater(run, [t], ExpectedRaterOut(tests=[{"test": tid, "rules": [
        {"rule": "r1", "against": [ids["A"]]}, {"rule": "r2", "against": [ids["tomato"], ids["C"]]}]}]))
    assert t.link == "agreed" and t.writer_rules[0]["rule_out"] == [ids["A"], ids["B"]]
    assert t.rules[0]["rule_out"] == [ids["A"]] and t.rules[1]["weaken"] == [ids["C"]]
    assert bayes.test_weights(run, t)[1:] == (0.3, 0.0)
    assert render("expected_rater", **step.context)


def test_score_absent_keeps_a_piece_with_no_data_rows_out_of_the_row_and_tells_the_final_step():
    from sheldon.methods.sheldon.schemas import AtomicScoreRowsResultOut

    run = _bay(score_combine="sum", score_row="outlier", score_absent="keep", **V5)
    ids = _list(run, [f"s{i}" for i in range(8)], group="fruit")
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "score by fall?", "method": "m fall", "measures": "fall", "scores_group": "fruit",
        "better": "lower"}]))
    t = run.state.atests[tid]
    t.status = "picked"
    scores = {ids[f"s{i}"]: 10.0 + (i % 3) * 0.1 for i in range(2, 8)}
    scores[ids["s1"]] = -5.0
    text = "\n".join(f"{p} {v}" for p, v in scores.items()) + f"\n{ids['s0']} rows 0"
    entries = [{"candidate": p, "score": v, "rows": 4} for p, v in scores.items()]
    entries.append({"candidate": ids["s0"], "score": 0.0, "rows": 0})
    out = AtomicScoreRowsResultOut(answer="scored", rule="scored", finding=text, scores=entries)
    at.apply_answer(run, t, out, [_printed(text)])
    assert t.absent == [ids["s0"]] and ids["s0"] not in t.score_row
    assert "no data rows for: s0" in t.answer
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert math.isclose(ch[ids["s0"]], ch[ids["s1"]])  # the test cannot count against a piece it has no data for
    assert math.isclose(ch[ids["s2"]] / ch[ids["s1"]], 0.3)
    step = at.run_step(run, t)
    r = render("test_run", **step.context)
    assert step.schema is AtomicScoreRowsResultOut and "rows 0" in r.system + r.user


def test_without_score_absent_the_score_form_has_no_rows_field():
    run = _bay(score_combine="sum", score_row="outlier", **V5)
    _list(run, ["s0", "s1", "s2"], group="fruit")
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "score by fall?", "method": "m fall", "measures": "fall", "scores_group": "fruit",
        "better": "lower"}]))
    step = at.run_step(run, run.state.atests[tid])
    r = render("test_run", **step.context)
    assert step.schema is AtomicScoreResultOut and "rows 0" not in r.system + r.user


def test_score_absent_median_counts_a_piece_with_no_rows_as_a_typical_piece():
    from sheldon.methods.sheldon.schemas import AtomicScoreRowsResultOut

    run = _bay(score_combine="sum", score_row="outlier", score_absent="median", **V5)
    ids = _list(run, [f"s{i}" for i in range(8)], group="fruit")
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "score by fall?", "method": "m fall", "measures": "fall", "scores_group": "fruit",
        "better": "lower"}]))
    t = run.state.atests[tid]
    t.status = "picked"
    scores = {ids[f"s{i}"]: 10.0 + (i % 3) * 0.1 for i in range(2, 8)}
    scores[ids["s1"]] = -5.0
    text = "\n".join(f"{p} {v}" for p, v in scores.items())
    entries = [{"candidate": p, "score": v, "rows": 4} for p, v in scores.items()]
    entries.append({"candidate": ids["s0"], "score": 0.0, "rows": 0})
    at.apply_answer(run, t, AtomicScoreRowsResultOut(answer="scored", rule="scored", finding=text, scores=entries),
                    [_printed(text)])
    denoise.code_check(run)
    ch = bayes.chances(run)
    assert t.absent == [ids["s0"]] and math.isclose(ch[ids["s0"]], ch[ids["s2"]])


def test_stop_without_gain_takes_no_fill_test_and_a_round_with_no_pick_ends_the_loop(monkeypatch):
    import asyncio

    from sheldon.core.types import Usage
    from sheldon.methods.sheldon import contenders as ct
    from sheldon.methods.sheldon.schemas import AtomicTestsScoredOut as Out
    from tests.test_bayes import _four

    run = _bay(pick_fill=True, stop_without_gain=True, pick_score="edges", **V5)
    _, rules = _four(run)
    at.apply_tests(run, Out(tests=[{"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "expected"}]))
    assert at.pick(run, 2) == []

    async def no_tests(r):
        return Usage()

    monkeypatch.setattr(at, "round", no_tests)
    for on, tested in ((True, False), (False, True)):
        r = _bay(stop_without_gain=on, **V5)
        _four(r)
        assert asyncio.run(ct.round(r))[1] is tested
