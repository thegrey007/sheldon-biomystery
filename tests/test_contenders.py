"""`contenders: true` (arm 3): list every answer, test the atomic claims that
remove the most, whittle on robust results."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from sheldon import smoke
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon import denoise
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import ClaimResultOut, ClaimsOut, ContendersOut, with_sets
from sheldon.methods.sheldon.state import SHELVED, State
from sheldon.methods.stage import Prompt
from tests.test_handin_flow import FlowRun

RECX4_Q = ("Identify the gene that was knocked down in the K562 cell line based on the provided transcript level "
           "quantification. The candidate list is: MBNL1, ADD3, VEGFA, RBFOX1, RBFOX2, PTBP1, QKI, SRSF1, SRSF2, "
           "HNRNPA1, NOVA1, SF3B1, HSP90AB1, EGR1, HBB, ALB, ACTB, RBM39, GADD45A.")
GENES = [g.strip() for g in RECX4_Q.split("is:")[1].rstrip(".").split(",")]


def _run(question="Which gene was knocked down?", **params):
    run = FlowRun(lambda p, t: None, {"denoise": True, "reject": True, "contenders": True, **params})
    run.task = SimpleNamespace(id="t", question=question, meta={})
    denoise.configure(run)
    run.state.reject_on = True
    ct.configure(run)
    return run


def _list(run, genes, group="gene"):
    out = ContendersOut(groups=[{"name": group, "answers": "the knocked-down gene"}],
                        pieces=[{"group": group, "statement": f"The gene is {g}", "value": g} for g in genes])
    ct.apply_contenders(run, out)
    return {run.state.hypotheses[h].subject: h for h in [p.id for p in run.state.pieces(group)]}


def _robust(run, oid):
    run.state.observations[oid].tier = "robust"


# ---- switch ----

def test_off_nothing_runs():
    run = FlowRun(lambda p, t: None, {})
    ct.configure(run)
    assert not run.state.contenders_on and not ct.settled(run)
    p = Prompt(system="", user="u")
    assert ct.extend(run, "finalize", p) is p


@pytest.mark.parametrize("bad", [{"mode": "session"}, {"predictions": True}, {"exploit_split": True},
                                 {"atomic": True}, {"select_mode": "decay"}, {"denoise": False}])
def test_what_it_cannot_run_with_is_refused(bad):
    with pytest.raises(ValueError, match="contenders cannot run with"):
        _run(**bad)


# ---- contenders ----

def test_the_listed_candidates_are_found_in_the_question():
    assert ct.offered(RECX4_Q) == GENES
    assert ct.offered("Which organ is this from?") == []


def test_a_later_comma_list_of_the_task_statement_is_not_taken_as_the_candidates():
    rules = ("\n\n## Rules\n\nNetwork access is limited to: conda.anaconda.org, repo.anaconda.com, ncbi.nlm.nih.gov, "
             "ensembl.org, uniprot.org, pypi.org.")
    q = ("Match each treatment group to the correct compound from the following candidates: Geldanamycin, "
         "Trichostatin A, Rapamycin, Doxorubicin. Provide your answer as a list matching each group (A, B, C, D) "
         "to its compound." + rules)
    assert ct.offered(q) == ["Geldanamycin", "Trichostatin A", "Rapamycin", "Doxorubicin"]
    assert ct.offered(RECX4_Q + rules) == GENES
    assert ct.offered("Name the candidate gene." + rules) == []


def test_a_list_missing_listed_candidates_is_sent_back_naming_them():
    run = _run(RECX4_Q)
    need = ct.contenders_step(run).require
    pieces = [{"group": "gene", "statement": f"The gene is {g}", "value": g} for g in GENES if g not in ("MBNL1", "ALB")]
    msg = need(ContendersOut(groups=[{"name": "gene", "answers": "x"}], pieces=pieces))
    assert "not among your pieces: MBNL1, ALB" in msg
    full = pieces + [{"group": "gene", "statement": "The gene is MBNL1", "value": "MBNL1"},
                     {"group": "gene", "statement": "The gene is ALB", "value": "ALB"}]
    assert need(ContendersOut(groups=[{"name": "gene", "answers": "x"}], pieces=full)) is None


def test_a_narrow_group_and_a_stray_piece_are_sent_back():
    run = _run()
    need = ct.contenders_step(run).require
    few = ContendersOut(groups=[{"name": "organ", "answers": "x"}],
                        pieces=[{"group": "organ", "statement": f"It is {o}", "value": o} for o in ("liver", "lung")])
    assert 'group "organ" has 2 pieces' in need(few)
    stray = ContendersOut(groups=[{"name": "organ", "answers": "x"}],
                          pieces=[{"group": "tissue", "statement": "s", "value": "v"}])
    assert 'names the group "tissue"' in need(stray)
    assert "no groups" in need(ContendersOut())


def test_contender_checks_names_the_list_checks_that_send_a_form_back():
    few = ContendersOut(groups=[{"name": "organ", "answers": "x"}],
                        pieces=[{"group": "organ", "statement": f"It is {o}", "value": o} for o in ("liver", "lung")])
    run = _run(contender_checks=["per_item", "listed"])
    need = ct.contenders_step(run).require
    assert need(few) is None
    assert "no groups" in need(ContendersOut())
    run = _run(RECX4_Q, contender_checks=["per_item", "listed"])
    pieces = [{"group": "gene", "statement": f"The gene is {g}", "value": g} for g in GENES[:3]]
    assert "not among your pieces" in ct.contenders_step(run).require(
        ContendersOut(groups=[{"name": "gene", "answers": "x"}], pieces=pieces))
    with pytest.raises(ValueError, match="contender_checks naming width"):
        _run(contender_checks=["width"])


def test_none_of_these_is_added_and_templates_expand():
    run = _run()
    ct.apply_contenders(run, ContendersOut(groups=[{"name": "sex", "answers": "the donor's sex",
                                                    "items": ["Sample_1", "Sample_2"], "values": ["female", "male"]}]))
    s = run.state
    assert set(s.groups) == {"sex: Sample_1", "sex: Sample_2"}
    assert sorted(h.statement for h in s.live_pieces("sex: Sample_1")) == [
        "None of the pieces listed for sex: Sample_1", "Sample_1 is female", "Sample_1 is male"]
    # a template group needs no minimum
    assert ct._need_contenders(run, False)(ContendersOut(groups=[{"name": "sex", "items": ["a"], "values": ["x", "y"]}])) is None


# ---- claims ----

def test_a_claim_must_cover_its_group_and_split_it():
    run = _run()
    ids = _list(run, ["MBNL1", "ACTB", "ALB"])
    none = [h.id for h in run.state.live_pieces("gene") if h.form == "none"][0]
    need = ct.claims_step(run).require
    base = dict(statement="s", test="t", true_if="a", false_if="b")
    left = ClaimsOut(claims=[{**base, "expects": [{"piece": ids["MBNL1"], "expects": "true"}]}])
    assert "leaves out live pieces" in need(left)
    same = ClaimsOut(claims=[{**base, "expects": [{"piece": p, "expects": "true"} for p in [*ids.values(), none]]}])
    assert "expects the same result" in need(same)
    ok = ClaimsOut(claims=[{**base, "expects": [{"piece": ids["MBNL1"], "expects": "true"},
                                                {"piece": ids["ACTB"], "expects": "false"},
                                                {"piece": ids["ALB"], "expects": "false"},
                                                {"piece": none, "expects": "–"}]}])
    assert need(ok) is None
    assert "has no false_if" in need(ClaimsOut(claims=[{**base, "false_if": ""}]))


def _claim(run, expects):
    return run.state.add_claim("s", f"test {len(run.state.claims)}", "a", "b", expects, 1)


def test_the_score_is_what_the_claim_is_sure_to_remove():
    run = _run()
    ids = _list(run, GENES)
    hidden = {"MBNL1", "ACTB", "ALB"}
    one_v_three = _claim(run, {ids["MBNL1"]: "true", ids["ACTB"]: "false", ids["ALB"]: "false", ids["SRSF1"]: "false"})
    sixteen_v_three = _claim(run, {ids[g]: ("false" if g in hidden else "true") for g in GENES})
    flat = _claim(run, {ids[g]: "true" for g in GENES})
    assert ct.score(run, one_v_three)[0] == 1
    assert ct.score(run, sixteen_v_three)[0] == 3
    assert ct.score(run, flat)[0] == 0
    picked = ct.pick(run, 3)
    assert [c.id for c in picked] == [sixteen_v_three.id, one_v_three.id]  # the flat claim is never picked


# ---- the test and the whittle ----

def _tested(run, expects, outcome):
    c = _claim(run, expects)
    c.status = "picked"
    oid = ct.apply_test(run, c, ClaimResultOut(outcome=outcome, finding="numbers"), [])
    return c, oid


def test_the_result_carries_the_expects_table_and_unclear_carries_nothing():
    run = _run()
    ids = _list(run, ["MBNL1", "ACTB", "ALB"])
    _, oid = _tested(run, {ids["MBNL1"]: "true", ids["ACTB"]: "false", ids["ALB"]: "–"}, "false")
    v = run.state.observations[oid].verdicts
    assert v[ids["MBNL1"]]["relation"] == "refutes" and v[ids["ACTB"]]["relation"] == "supports"
    assert ids["ALB"] not in v
    _, oid2 = _tested(run, {ids["MBNL1"]: "true", ids["ACTB"]: "false"}, "unclear")
    assert run.state.observations[oid2].verdicts == {}


def test_whittle_removes_on_robust_only_and_never_empties_a_group():
    run = _run()
    ids = _list(run, ["MBNL1", "ACTB", "ALB"])
    c, oid = _tested(run, {ids["MBNL1"]: "true", ids["ACTB"]: "false", ids["ALB"]: "false"}, "true")
    run.state.observations[oid].tier = "fragile"
    assert ct.whittle(run) == [] and c.applied
    c2, oid2 = _tested(run, {ids["MBNL1"]: "true", ids["ACTB"]: "false", ids["ALB"]: "false"}, "true")
    _robust(run, oid2)
    assert sorted(ct.whittle(run)) == sorted([ids["ACTB"], ids["ALB"]])
    assert run.state.hypotheses[ids["ACTB"]].rejected == [oid2]
    # a robust result against every live piece removes none of them
    live = [h.id for h in run.state.live_pieces("gene")]
    _, oid3 = _tested(run, {p: "true" for p in live[:1]} | {p: "false" for p in live[1:]}, "false")
    run.state.observations[oid3].verdicts = {p: {"relation": "refutes", "why": ""} for p in live}
    _robust(run, oid3)
    assert ct.whittle(run) == []
    assert any(k == "contenders.conflict" for k, _ in run.events)


def test_settled_and_needed():
    run = _run()
    ids = _list(run, ["MBNL1", "ACTB"])
    s = run.state
    assert not ct.settled(run)
    none = [h for h in s.live_pieces("gene") if h.form == "none"][0]
    s.reject(s.hypotheses[ids["ACTB"]], ["o1"], "r", 1)
    s.reject(none, ["o1"], "r", 1)
    assert ct.settled(run)
    s.reject(s.hypotheses[ids["MBNL1"]], ["o1"], "r", 1)
    none.status = "tested"
    assert not ct.settled(run) and ct.needed(run)[0] == ["gene"]  # only "none of these" left


def test_a_range_is_narrowed_into_finer_ranges():
    run = _run()
    ct.apply_contenders(run, ContendersOut(groups=[{"name": "size", "answers": "genome size"}], pieces=[
        {"group": "size", "statement": "1-10 Mb", "value": "1-10", "form": "range"},
        {"group": "size", "statement": "10-100 Mb", "value": "10-100", "form": "range"}]))
    s = run.state
    coarse = [h for h in s.live_pieces("size") if h.subject == "1-10"][0]
    assert coarse.id in ct.needed(run)[1]
    run.round = 2
    ct.apply_contenders(run, ContendersOut(pieces=[
        {"group": "size", "statement": "1-5 Mb", "value": "1-5", "form": "range", "precise": True, "narrows": coarse.id},
        {"group": "size", "statement": "5-10 Mb", "value": "5-10", "form": "range", "precise": True, "narrows": coarse.id}]))
    assert coarse.status == SHELVED and coarse.reason.startswith("narrowed into")


def _set_run(**params):
    run = _run("Who are the parents of subject Q?", **params)
    # the form `contender_sets` offers; without the switch the list step's schema has no set at all
    ct.apply_contenders(run, with_sets(ContendersOut)[0](groups=[{"name": "mother", "answers": "the mother"}], pieces=[
        {"group": "mother", "statement": "the individuals whose relatedness to Q is 0.4-0.6",
         "value": "relatedness 0.4-0.6", "form": "set"}]))
    return run


def test_a_set_is_never_final_and_is_narrowed_into_named_members():
    run = _set_run(contender_sets=True)
    s = run.state
    [rule] = [h for h in s.live_pieces("mother") if h.form == "set"]
    assert not ct.settled(run) and rule.id in ct.needed(run)[1]
    run.round = 2
    ct.apply_contenders(run, with_sets(ContendersOut)[0](pieces=[
        {"group": "mother", "statement": "I7", "value": "I7", "narrows": rule.id},
        {"group": "mother", "statement": "I9", "value": "I9", "narrows": rule.id}]))
    assert rule.status == SHELVED and rule.reason.startswith("narrowed into")
    assert {h.subject for h in s.live_pieces("mother") if h.form == "value"} == {"I7", "I9"}


def test_without_the_switch_a_set_piece_is_a_value():
    run = _set_run()
    assert [h.form for h in run.state.live_pieces("mother") if h.form != "none"] == ["value"]


def test_the_list_schema_offers_a_set_only_under_the_switch():
    assert '"set"' not in json.dumps(ct.contenders_step(_run("Q?")).schema.model_json_schema())
    assert '"set"' in json.dumps(ct.contenders_step(_run("Q?", contender_sets=True)).schema.model_json_schema())


def test_the_set_text_renders_only_with_the_switch():
    on = ct.contenders_step(_set_run(contender_sets=True), later=True)
    off = ct.contenders_step(_set_run(), later=True)
    assert on.context["sets"] is True and off.context["sets"] is False


# ---- prompts, snapshot, loop ----

def test_the_prompts_render():
    run = _run(RECX4_Q)
    _list(run, ["MBNL1", "ACTB"])
    for step in (ct.contenders_step(run), ct.contenders_step(run, later=True), ct.claims_step(run),
                 ct.test_step(run, _claim(run, {}))):
        p = render(step.template, **step.context)
        assert p.system and p.user
    later = render("contenders", **ct.contenders_step(run, later=True).context).user
    assert "Only these groups need work" in later
    test = render("claim_test", **ct.test_step(run, _claim(run, {})).context).user
    assert "MBNL1" not in test  # the tester never sees the pieces
    fin = ct.extend(run, "finalize", Prompt(system="", user="u")).user
    assert "## Contenders" in fin and "The gene is MBNL1" in fin


def test_judge_is_skipped():
    run = _run()
    assert denoise.judge_pairs(run) == ([], [])


def test_the_state_survives_a_snapshot():
    run = _run()
    ids = _list(run, ["MBNL1", "ACTB"])
    _claim(run, {ids["MBNL1"]: "true", ids["ACTB"]: "false"})
    back = State.restore(json.loads(json.dumps(run.state.snapshot())))
    assert back.groups == run.state.groups and back.claims["c1"].expects == run.state.claims["c1"].expects
    assert back.hypotheses[ids["MBNL1"]].group == "gene"


async def test_the_loop_runs_offline():
    seen = []
    summary = await smoke.run("staged", params={"denoise": True, "reject": True, "contenders": True},
                              inspect=lambda runs: seen.extend(p.read_text() for p in runs.glob("*/traces/*.jsonl")))
    assert summary["errors"] == 0 and summary["n"] == 3
    assert any('"contenders.round"' in t for t in seen)


def test_the_config():
    from pathlib import Path  # noqa: PLC0415

    from sheldon.core.config import Config  # noqa: PLC0415

    cfg = Config.load(Path(__file__).resolve().parents[1] / "configs/biomysterybench/49_contenders.yaml")
    assert cfg.tasks == "recx4bsaa5zoxy3nv,hb028" and cfg.params["contenders"] is True
    assert cfg.params["mode"] == "staged" and cfg.params["denoise"] is True
    assert not any(cfg.params.get(k) for k in ("predictions", "exploit_split", "prove_disprove", "atomic"))


# ---- fixes for patterns 1 and 2: kinds, widen, graded expectations, the expects check ----

from sheldon.methods.sheldon.schemas import ClaimsOutGraded, ContendersOutKind, ExpectsCheckOut  # noqa: E402

SULFAS = ["sulfacetamide", "sulfachloropyridazine", "sulfadiazine", "sulfadimethoxine", "sulfadoxine",
          "sulfaethidole", "sulfaguanidine", "sulfamerazine", "sulfamethazine", "sulfamethizole",
          "sulfamethoxazole", "sulfamethoxypyridazine", "sulfamonomethoxine", "sulfamoxole", "sulfanilamide",
          "sulfapyridine", "sulfasalazine", "sulfathiazole", "sulfisomidine", "sulfisoxazole"]  # hb048's real list


def _fixed(**extra):
    return _run("What parent drug was administered?", contender_kinds=4, contender_widen=True,
                expect_grades=True, expects_check=True, likely_strikes=2, **extra)


def test_hb048s_one_family_is_sent_back_and_four_kinds_pass():
    run = _fixed()
    step = ct.contenders_step(run)
    assert step.schema is ContendersOutKind
    one = ContendersOutKind(groups=[{"name": "drug", "answers": "x"}], pieces=[
        {"group": "drug", "statement": f"It is {d}", "value": d, "kind": "sulfonamide"} for d in SULFAS])
    assert 'spans 1 kind(s) (sulfonamide)' in step.require(one)
    lopsided = ContendersOutKind(groups=[{"name": "drug", "answers": "x"}], pieces=[
        {"group": "drug", "statement": f"It is {d}", "value": d, "kind": "sulfonamide"} for d in SULFAS[:12]] + [
        {"group": "drug", "statement": f"It is k{i}", "value": f"k{i}", "kind": f"kind {i % 3}"} for i in range(6)])
    assert 'holds 12 of 18 pieces' in step.require(lopsided)
    spread = ContendersOutKind(groups=[{"name": "drug", "answers": "x"}], pieces=[
        {"group": "drug", "statement": f"It is d{i}", "value": f"d{i}", "kind": f"kind {i % 4}"} for i in range(8)])
    assert step.require(spread) is None
    nokind = ContendersOutKind(groups=[{"name": "drug", "answers": "x"}], pieces=[
        {"group": "drug", "statement": f"It is d{i}", "value": f"d{i}"} for i in range(8)])
    assert "has no kind" in step.require(nokind)
    # a template group and a question-given list are exempt
    tpl = ContendersOutKind(groups=[{"name": "sex", "items": ["a"], "values": ["x", "y"]}])
    assert step.require(tpl) is None
    given = _run(RECX4_Q, contender_kinds=4)
    full = ContendersOutKind(groups=[{"name": "gene", "answers": "x"}], pieces=[
        {"group": "gene", "statement": f"The gene is {g}", "value": g, "kind": "same"} for g in GENES])
    assert ct.contenders_step(given).require(full) is None


def test_the_list_reopens_when_one_named_piece_is_left_or_after_a_conflict():
    run = _fixed()
    ids = _list(run, ["sulfamethizole", "sulfadiazine"], group="drug")
    run.state.reject(run.state.hypotheses[ids["sulfadiazine"]], ["o1"], "r", 1)
    run.round = 2
    assert ct.needed(run)[0] == ["drug"]  # sulfamethizole + none of these
    run.state.reopened["drug"] = 2
    run.round = 3
    assert ct.needed(run)[0] == []  # not again straight away
    run.state.reopen_now.add("drug")
    assert ct.needed(run)[0] == ["drug"]
    off = _run()
    oids = _list(off, ["a1", "b1"])
    off.state.reject(off.state.hypotheses[oids["b1"]], ["o1"], "r", 1)
    assert ct.needed(off)[0] == []  # off: unchanged


def test_graded_score_counts_only_must():
    run = _fixed()
    ids = _list(run, ["A", "B", "C", "D"])
    c = _claim(run, {ids["A"]: "must true", ids["B"]: "must false", ids["C"]: "likely false", ids["D"]: "likely false"})
    assert ct.score(run, c)[0] == 1 and ct.score(run, c)[1] == 1
    soft = _claim(run, {ids["A"]: "likely true", ids["B"]: "likely false"})
    assert ct.score(run, soft)[0] == 0  # never picked on likely alone
    assert ct.claims_step(run).schema is ClaimsOutGraded


def test_must_removes_at_once_and_likely_takes_two_strikes_from_different_claims():
    run = _fixed()
    ids = _list(run, ["diabetes", "barth", "ataxia"])
    c1, o1 = _tested(run, {ids["diabetes"]: "likely true", ids["barth"]: "must true", ids["ataxia"]: "must false"},
                     "false")
    _robust(run, o1)
    assert ct.whittle(run) == [ids["barth"]]  # must: removed; likely: one strike
    d = run.state.hypotheses[ids["diabetes"]]
    assert d.status != SHELVED and d.strikes == [c1.id]
    assert "1 strike: c1" in run.state.render_pieces()
    # the same claim's observation applied again adds no second strike
    c1.applied = False
    ct.whittle(run)
    assert d.strikes == [c1.id] and d.status != SHELVED
    c2, o2 = _tested(run, {ids["diabetes"]: "likely true", ids["ataxia"]: "likely false"}, "false")
    _robust(run, o2)
    assert ids["diabetes"] in ct.whittle(run) and d.status == SHELVED


def test_hb028s_real_removals_become_one_strike_each_when_likely():
    """c3 of the 4-round run (heart acylcarnitine enriched -> false) and c11 of the 8-round run
    (heart cardiolipin reduced -> true): each had diabetes on the losing side."""
    run = _fixed()
    ids = _list(run, ["Type 2 diabetes", "Diabetic cardiomyopathy", "Friedreich ataxia", "Barth syndrome"])
    _, o3 = _tested(run, {ids["Type 2 diabetes"]: "likely true", ids["Diabetic cardiomyopathy"]: "likely true",
                          ids["Friedreich ataxia"]: "must false", ids["Barth syndrome"]: "likely false"}, "false")
    _robust(run, o3)
    _, o11 = _tested(run, {ids["Diabetic cardiomyopathy"]: "likely false", ids["Barth syndrome"]: "likely true",
                           ids["Type 2 diabetes"]: "–", ids["Friedreich ataxia"]: "likely true"}, "true")
    _robust(run, o11)
    ct.whittle(run)
    s = run.state
    assert s.hypotheses[ids["Type 2 diabetes"]].status != SHELVED
    assert len(s.hypotheses[ids["Diabetic cardiomyopathy"]].strikes) == 2  # c3 and c11: two strikes, removed
    assert s.hypotheses[ids["Diabetic cardiomyopathy"]].status == SHELVED


def test_the_expects_check_only_downgrades_must():
    run = _fixed()
    ids = _list(run, ["A", "B", "C"])
    c = _claim(run, {ids["A"]: "must true", ids["B"]: "must false", ids["C"]: "likely false"})
    c.score = ct.score(run, c)[0]
    step = ct.check_step(run, [c])
    assert step.tools is False and "must true" in step.context["claims"]
    p = render(step.template, **step.context)
    assert "before any test is run" in p.system
    done = ct.apply_check(run, [c], ExpectsCheckOut(downgrade=[
        {"claim": c.id, "piece": ids["A"], "why": "w"}, {"claim": c.id, "piece": ids["C"], "why": "w"}]))
    assert done == [f"{c.id}:{ids['A']}"]
    assert c.expects == {ids["A"]: "likely true", ids["B"]: "must false", ids["C"]: "likely false"}
    assert c.score == 0


def test_the_fixed_prompts_render():
    run = _fixed()
    _list(run, ["A", "B"])
    con = render("contenders", **ct.contenders_step(run).context).system
    assert "Spread the net across kinds of answer" in con
    later = render("contenders", **ct.contenders_step(run, later=True).context).user
    assert "kinds not yet listed" in later
    cl = render("claims", **ct.claims_step(run).context).system
    assert "strong true / strong false" in cl and "Use the whole scale" in cl and "must" not in cl
    off = _run()
    assert "kinds of answer" not in render("contenders", **ct.contenders_step(off).context).system
    assert "strong true" not in render("claims", **ct.claims_step(off).context).system


def test_expects_check_needs_grades():
    with pytest.raises(ValueError, match="expects_check without expect_grades"):
        _run(expects_check=True)


async def test_the_loop_runs_offline_with_the_fixes():
    summary = await smoke.run("staged", params={"denoise": True, "reject": True, "contenders": True,
                                                "contender_kinds": 4, "contender_widen": True,
                                                "expect_grades": True, "expects_check": True})
    assert summary["errors"] == 0 and summary["n"] == 3


def test_the_fixed_config():
    from pathlib import Path  # noqa: PLC0415

    from sheldon.core.config import Config  # noqa: PLC0415

    cfg = Config.load(Path(__file__).resolve().parents[1] / "configs/biomysterybench/51_contenders_fixed.yaml")
    assert cfg.tasks == "hb048,hb028,recx4bsaa5zoxy3nv" and cfg.max_rounds == 8
    assert cfg.params["contender_kinds"] == 4 and cfg.params["expect_grades"] and cfg.params["expects_check"]


# ---- the set picker, the strong / lean scale and the two odds modes (`contender_set`) ----

def _set(odds="equal", **extra):
    return _run("What parent drug was administered?", expect_grades=True, likely_strikes=2,
                contender_set=True, contender_odds=odds, contender_k=8, **extra)


def _pool(run, n, group="drug"):
    """n named pieces plus "none of these"."""
    ids = _list(run, [f"D{i}" for i in range(n)], group)
    none = [h.id for h in run.state.live_pieces(group) if h.form == "none"][0]
    return [ids[f"D{i}"] for i in range(n)], none


def test_the_expected_removal_numbers():
    run = _set()
    p, none = _pool(run, 39)  # 40 live, as hb003
    c2 = _claim(run, {**{x: "strong true" for x in p[:4]}, **{x: "strong false" for x in p[4:]}, none: "–"})
    assert abs(ct.p_true(run, c2, ct.shares(run)) - 4.5 / 40) < 1e-9
    assert abs(ct.expected(run, c2) - (35 * 4.5 / 40 + 4 * 35.5 / 40)) < 1e-9  # about 7.5
    assert round(ct.expected(run, c2), 1) == 7.5
    one_v_one = _claim(run, {p[0]: "strong true", p[1]: "strong false"})
    assert round(ct.expected(run, one_v_one), 1) == 1.0
    even = _claim(run, {**{x: "strong true" for x in p[:20]}, **{x: "strong false" for x in p[20:]}, none: "strong false"})
    assert round(ct.expected(run, even), 1) == 20.0
    lean = _claim(run, {p[0]: "lean true", p[1]: "lean false"})
    assert round(ct.expected(run, lean), 2) == 0.5  # a lean miss is half a removal


def test_all_lean_claims_are_still_picked():
    """Config 52, hb028 round 1, c5: 4 likely true, 14 likely false; it scored 0 and was never tested."""
    run = _set()
    p, none = _pool(run, 17)
    c5 = _claim(run, {**{x: "lean true" for x in p[:4]}, **{x: "lean false" for x in p[4:]}, none: "lean false"})
    assert [c.id for c in ct.pick(run, 8)] == [c5.id]
    old = _run("q", expect_grades=True, likely_strikes=2)  # the old picker no longer stops at a 0 sure-score
    q, n2 = _pool(old, 17)
    same = _claim(old, {**{x: "likely true" for x in q[:4]}, **{x: "likely false" for x in q[4:]}, n2: "likely false"})
    assert ct.score(old, same)[0] == 0 and [c.id for c in ct.pick(old, 3)] == [same.id]


def test_the_set_prefers_new_pieces_over_a_repeat():
    run = _set()
    p, _ = _pool(run, 8)
    a = _claim(run, {p[0]: "strong true", p[1]: "strong false"})
    a2 = _claim(run, {p[0]: "strong true", p[1]: "strong false", p[2]: "lean false"})
    b = _claim(run, {p[3]: "strong true", p[4]: "strong false"})
    picked = [c.id for c in ct.pick(run, 2)]
    assert picked[0] == a2.id and picked[1] == b.id  # b reaches new pieces; a repeats a2's
    assert a.status == "proposed"


def test_a_short_pool_picks_what_it_has_and_logs_it():
    run = _set()
    p, _ = _pool(run, 4)
    _claim(run, {p[0]: "strong true", p[1]: "strong false"})
    assert len(ct.pick(run, 8)) == 1
    assert any(k == "contenders.pick_short" for k, _ in run.events)


def _apply_robust(run, expects, outcome):
    c, oid = _tested(run, expects, outcome)
    _robust(run, oid)
    ct.whittle(run)
    return c


def test_evidence_weights_and_shares():
    run = _set("evidence", evidence_floor=0.2)
    p, none = _pool(run, 3)
    _apply_robust(run, {p[0]: "strong true", p[1]: "lean true", p[2]: "lean false"}, "true")
    w = ct.weights(run)
    assert w[p[0]] == 2.0 and w[p[1]] == 1.5 and w[p[2]] == 0.5 and w[none] == 1.0
    assert run.state.hypotheses[p[2]].strikes  # the lean miss is also a strike
    sh = ct.shares(run)
    tot = 2.0 + 1.5 + 0.5 + 1.0
    assert abs(sh[p[0]] - (0.8 * 2.0 / tot + 0.2 / 4)) < 1e-9
    assert abs(sum(sh.values()) - 1.0) < 1e-9
    # a fragile result changes nothing
    c, oid = _tested(run, {p[0]: "strong false", p[1]: "strong true"}, "true")
    run.state.observations[oid].tier = "fragile"
    ct.whittle(run)
    assert ct.weights(run)[p[0]] == 2.0
    assert "evidence share" in ct.render_pieces(run)


def test_equal_odds_ignore_the_evidence_and_evidence_odds_change_the_pick():
    def setup(odds):
        run = _set(odds)
        p, none = _pool(run, 5)
        for _ in range(2):  # D0 matched two robust results; the others did not
            _apply_robust(run, {p[0]: "strong true", p[1]: "lean false", p[2]: "lean false"}, "true")
        lead = _claim(run, {p[0]: "strong true", **{x: "strong false" for x in p[1:]}, none: "strong false"})
        rest = _claim(run, {p[3]: "strong true", p[4]: "strong false"})
        return run, lead, rest
    eq, lead_e, rest_e = setup("equal")
    assert len(set(ct.shares(eq).values())) == 1
    ev, lead_v, rest_v = setup("evidence")
    assert ct.shares(ev)[next(iter(lead_v.expects))] > 0.3
    # the leader-vs-rest claim is near 50/50 on the evidence, so it removes more than on equal odds
    assert ct.expected(ev, lead_v) > ct.expected(eq, lead_e)
    assert ct.pick(ev, 1)[0].id == lead_v.id


def test_strong_misses_remove_at_once_and_two_lean_misses_remove():
    run = _set()
    p, _ = _pool(run, 4)
    _apply_robust(run, {p[0]: "strong true", p[1]: "lean true", p[2]: "strong false"}, "false")
    s = run.state
    assert s.hypotheses[p[0]].status == SHELVED and s.hypotheses[p[1]].status != SHELVED
    _apply_robust(run, {p[1]: "lean true", p[3]: "lean false"}, "false")
    assert s.hypotheses[p[1]].status == SHELVED


def test_flat_grades_and_uncovered_pieces_are_sent_back_once():
    run = _set()
    p, none = _pool(run, 3)
    need = ct.claims_step(run).require
    base = dict(statement="s", test="t", true_if="a", false_if="b")
    flat = ClaimsOutGraded(claims=[{**base, "expects": [{"piece": p[0], "expects": "lean true"},
                                                        {"piece": p[1], "expects": "lean false"},
                                                        {"piece": p[2], "expects": "lean false"}]}])
    assert "every expectation you wrote is lean" in need(flat)
    assert need(flat) is None  # once only, then kept and logged
    assert any(k == "contenders.flat_grades" for k, _ in run.events)
    need2 = ct.claims_step(run).require
    part = ClaimsOutGraded(claims=[{**base, "expects": [{"piece": p[0], "expects": "strong true"},
                                                        {"piece": p[1], "expects": "lean false"}]}])
    msg = need2(part)  # p[2] left out: no send-back for leaving it out, one for nobody covering it
    assert "leaves out" not in msg and f"no claim says what {p[2]}" in msg and none not in msg
    assert need2(part) is None
    assert any(k == "contenders.uncovered" for k, _ in run.events)


def test_omitted_pieces_count_as_no_view_and_grades_are_logged():
    run = _set()
    p, none = _pool(run, 3)
    out = ClaimsOutGraded(claims=[{"statement": "s", "test": "t", "true_if": "a", "false_if": "b",
                                   "expects": [{"piece": p[0], "expects": "strong true"},
                                               {"piece": p[1], "expects": "lean false"}]}])
    made = ct.apply_claims(run, out)
    c = run.state.claims[made[0]]
    assert p[2] not in c.expects and set(ct.removal(run, c, ct.shares(run))) == {p[0], p[1]}
    ev = [kw for k, kw in run.events if k == "contenders.claims"][-1]
    assert ev["grades"] == {"strong": 1, "lean": 1, "dash": 0} and isinstance(c.score, float)


def test_the_set_prompt_renders():
    run = _set()
    _pool(run, 3)
    cl = render("claims", **ct.claims_step(run).context).system
    assert "8 will be tested this round" in cl and "predicts nothing about it (–)" in cl


def test_the_set_configs():
    from pathlib import Path  # noqa: PLC0415

    from sheldon.core.config import Config  # noqa: PLC0415

    root = Path(__file__).resolve().parents[1] / "configs/biomysterybench"
    eq = Config.load(root / "53_contenders_set_equal.yaml")
    ev = Config.load(root / "54_contenders_set_evidence.yaml")
    assert eq.tasks == ev.tasks == "hb048,hb028" and eq.max_rounds == ev.max_rounds == 5
    for cfg in (eq, ev):
        assert cfg.params["contender_set"] and cfg.params["contender_k"] == 8 and cfg.params["n_claims"] == 12
        assert cfg.params["expect_grades"] and not cfg.params["expects_check"]
        assert cfg.params["denoise_max_findings"] == 12
    assert eq.params["contender_odds"] == "equal" and ev.params["contender_odds"] == "evidence"
    assert eq.tag != ev.tag


# ---- contender_first_solve ----

def test_the_first_solve_answer_is_shown_and_sent_back_once_when_missing():
    run = _run("Which organ is this from?", contender_first_solve=True)
    run.state.first_solve = "liver"
    step = ct.contenders_step(run)
    assert "answered: liver" in render(step.template, **step.context).system
    group = [{"name": "organ", "answers": "x"}]
    others = [{"group": "organ", "statement": f"It is {o}", "value": o}
              for o in ("lung", "heart", "kidney", "brain", "skin", "gut", "spleen", "bone")]
    need = step.require
    assert "the first solve answered 'liver'" in need(ContendersOut(groups=group, pieces=others))
    assert need(ContendersOut(groups=group, pieces=others)) is None
    fresh = ct.contenders_step(run).require
    assert fresh(ContendersOut(groups=group, pieces=others + [{"group": "organ", "statement": "It is liver",
                                                               "value": "Liver"}])) is None


def test_without_the_first_solve_the_list_prompt_has_no_first_solve_line():
    run = _run("Which organ is this from?")
    step = ct.contenders_step(run)
    assert "first solve" not in render(step.template, **step.context).system


def test_the_first_solve_runs_once_and_keeps_its_answer(monkeypatch):
    import asyncio

    from sheldon.core.types import Usage
    from sheldon.methods import base, direct

    calls = []

    async def fake_ask(ctx, prompt, **kw):
        calls.append(kw.get("tag"))
        return "The cells express albumin.\n\n**Final answer:** liver", Usage()

    monkeypatch.setattr(base, "ask", fake_ask)
    monkeypatch.setattr(base, "answer_from_text", lambda ctx, task, text: text)
    monkeypatch.setattr(direct, "build_prompt", lambda task, ctx, rule: task.question)
    run = _run("Which organ is this from?", contender_first_solve=True)
    asyncio.run(ct.first_solve(run))
    assert calls == ["first_solve"] and run.state.first_solve == "liver"
    assert State.restore(run.state.snapshot()).first_solve == "liver"


def test_the_first_solve_answer_is_the_last_final_answer_line():
    assert ct.first_solve_answer("work\nFinal answer: 76%\nmore\n**Final answer:** 77%") == "77%"
    assert ct.first_solve_answer("Answer: liver") == ""


def test_the_analyses_answers_are_shown_and_sent_back_once_when_missing():
    run = _run("Which organ is this from?", contender_analyses=True)
    run.state.analysis_candidates = [{"analyst": 1, "lead": "liver", "rival": "kidney"},
                                     {"analyst": 2, "lead": "heart (low confidence)", "rival": ""}]
    step = ct.contenders_step(run)
    system = render(step.template, **step.context).system
    assert "analysis 1: leading answer liver; strongest rival kidney" in system
    group = [{"name": "organ", "answers": "x"}]
    others = [{"group": "organ", "statement": f"It is {o}", "value": o}
              for o in ("lung", "brain", "skin", "gut", "spleen", "bone", "kidney", "heart")]
    need = step.require
    assert "'liver'" in need(ContendersOut(groups=group, pieces=others))
    assert need(ContendersOut(groups=group, pieces=others)) is None
    fresh = ct.contenders_step(run).require
    assert fresh(ContendersOut(groups=group, pieces=others + [{"group": "organ", "statement": "It is liver",
                                                               "value": "Liver"}])) is None


def test_without_analyses_the_list_prompt_has_no_analyses_line():
    step = ct.contenders_step(_run("Which organ is this from?"))
    assert "independent analyses" not in render(step.template, **step.context).system


def test_the_analyses_run_once_and_keep_their_leads_and_rivals(monkeypatch):
    import asyncio

    from sheldon.core.types import Usage
    from sheldon.methods import multi_angle

    calls = []

    async def fake_run(task, ctx, **kw):
        calls.append(kw)
        return (["## Leading answer\nliver\n## Strongest rival\nkidney", "## Leading answer\nheart. x"], "",
                Usage())

    monkeypatch.setattr(multi_angle, "run_analyses", fake_run)
    run = _run("Which organ is this from?", contender_analyses=True, analyses_contract=True, analyse_steps=12)
    asyncio.run(ct.analyses(run))
    assert calls[0]["contract"] is True and calls[0]["analyse_steps"] == 12 and len(calls) == 1
    assert run.state.analysis_candidates == [{"analyst": 1, "lead": "liver", "rival": "kidney"},
                                             {"analyst": 2, "lead": "heart", "rival": ""}]
    assert State.restore(run.state.snapshot()).analysis_candidates == run.state.analysis_candidates


# ---- contender_many ----

@pytest.mark.parametrize("q, many", [("Which genes were knocked out in samples 1,2,3?", True),
                                     ("Identify the six samples that were treated.", True),
                                     ("Identify all samples from female donors.", True),
                                     ("Which gene was knocked down?", False),
                                     ("Which virus was used?", False),
                                     ("What species is the host?", False)])
def test_a_question_that_asks_for_several_values_is_found(q, many):
    assert ct.asks_many(q) is many


def test_one_group_of_single_values_for_a_plural_question_is_sent_back_once():
    q = "Which genes were knocked out in samples 1,2,3?"
    run = _run(q, contender_many=True)
    step = ct.contenders_step(run)
    assert "each candidate as an item" in render(step.template, **step.context).system
    one = ContendersOut(groups=[{"name": "gene", "answers": "x"}],
                        pieces=[{"group": "gene", "statement": f"It is {g}", "value": g} for g in GENES[:8]])
    assert "asks for several values" in step.require(one)
    assert step.require(one) is None
    template = ContendersOut(groups=[{"name": "knocked out", "answers": "x", "items": GENES[:3],
                                      "values": ["in", "not in"]}])
    assert ct.contenders_step(run).require(template) is None
    off = _run(q)
    assert ct.contenders_step(off).require(one) is None
    assert "each candidate as an item" not in render(ct.contenders_step(off).template,
                                                     **ct.contenders_step(off).context).system
