"""`prove_disprove: true` (arm 1: a prover and a disprover on every hypothesis)
and `atomic: true` (arm 2: one atomic claim, one yes/no test)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from sheldon import smoke
from sheldon.methods.sheldon import atomic, prove
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.run import Step
from sheldon.methods.sheldon.schemas import ExploreOut, HypothesisDraft, LocalBatchOut, ReviseOut
from sheldon.methods.sheldon.stages import select_step
from sheldon.methods.sheldon.state import State
from sheldon.methods.stage import submit_tool
from tests.test_handin_flow import FlowRun

# The real list hypotheses from the fix 5 recx4 runs (decay h4 and h8, support h3).
DECAY_H4 = ("The knocked-down gene is a candidate with no measurable gene-level drop (ACTB, MBNL1 and ALB are "
            "absent from the transcript file; RBFOX1, NOVA1 and HBB have at most about 17 counts)")
DECAY_H8 = ("No measured candidate gene shows a gene-level drop beyond the genome median; the knocked-down gene "
            "is a non-expressed candidate (ACTB, MBNL1 and ALB absent from the quantification).")
SUPPORT_H3 = ("A splicing factor among the candidates (SRSF2, HNRNPA1, SF3B1, PTBP1 or RBM39 class) is knocked "
              "down with a weak own-transcript footprint")


def _run(**params):
    run = FlowRun(lambda p, t: None, params)
    prove.configure(run)
    return run


def _step(tag, schema, context=None, require=None):
    return Step("explore", context or {}, schema, submit_tool("submit_x", "", schema), tag, require=require)


def _atomic_draft(**kw):
    d = dict(subject="MBNL1", statement="MBNL1 is the knocked-down gene",
             test="compare MBNL1-dependent exon inclusion in kd vs control",
             true_if="inclusion shifts in both kd replicates", false_if="inclusion stays inside the control spread")
    d.update(kw)
    return SimpleNamespace(**d)


# ---- off ----

def test_off_nothing_changes():
    run = _run()
    step = _step("explore", ExploreOut)
    assert prove.adapt(run, step) is step
    assert not run.state.tests_on and not run.state.atomic_on
    p = render("select", **select_step(run).context)
    assert prove.extend(run, "select", p) is p


def test_atomic_turns_on_the_tests():
    run = _run(atomic=True)
    assert run.state.tests_on and run.state.atomic_on


# ---- the forms ----

def test_arm1_adds_prover_and_disprover_to_every_claim_and_results_to_candidate_analysis():
    hyp = prove.augment(HypothesisDraft, atomic=False, results=False)
    assert {"prover", "disprover"} <= set(hyp.model_fields)
    batch = prove.augment(LocalBatchOut, atomic=False, results=True)
    assert "test_results" in batch.model_fields
    item = batch.model_fields["results"].annotation.__args__[0]
    assert "prover" in item.model_fields  # a revision carries its own tests
    revise = prove.augment(ReviseOut, atomic=False, results=False)
    assert "prover" in revise.model_fields["ops"].annotation.__args__[0].model_fields


def test_arm2_has_one_subject_one_test_and_its_two_outcomes():
    hyp = prove.augment(HypothesisDraft, atomic=True, results=False)
    assert {"subject", "test", "true_if", "false_if"} <= set(hyp.model_fields)
    assert "prover" not in hyp.model_fields
    assert "one piece of information" in hyp.model_fields["statement"].description
    res = prove.augment(LocalBatchOut, atomic=True, results=True).model_fields["test_results"]
    assert "AtomicResult" in str(res.annotation)


# ---- arm 1 hand-in ----

def test_explore_is_sent_back_without_both_tests():
    run = _run(prove_disprove=True)
    step = prove.adapt(run, _step("explore", ExploreOut))
    need = step.require
    form = step.schema
    missing = form(hypotheses=[{"statement": "gene X is the target", "rationale": "r", "prover": "X falls"}])
    assert "hypothesis 1 has no disprover" in need(missing)
    same = form(hypotheses=[{"statement": "s", "rationale": "r", "prover": "X falls", "disprover": "x falls"}])
    assert "same text" in need(same)
    ok = form(hypotheses=[{"statement": "s", "rationale": "r", "prover": "X falls", "disprover": "X is flat"}])
    assert need(ok) is None


def test_the_round1_require_is_kept():
    run = _run(prove_disprove=True)
    step = prove.adapt(run, _step("explore", ExploreOut, require=lambda out: "need hypotheses"))
    assert step.require(step.schema()) == "need hypotheses"


def test_candidate_analysis_is_sent_back_for_an_unreported_test():
    run = _run(prove_disprove=True)
    s = run.state
    h = s.add("gene X is the target", "r", "", 1)
    prove.link(run, h, SimpleNamespace(prover="X falls in kd", disprover="X is flat"))
    step = prove.adapt(run, _step("candidate_analysis.batch.1", LocalBatchOut, {"hypotheses": [{"id": h.id}]}))
    need = step.require
    msg = need(step.schema(test_results=[{"test": "t1", "outcome": "seen"}]))
    assert msg and "t2 (the disprover of h1)" in msg
    assert need(step.schema(test_results=[{"test": "t1", "outcome": "seen"},
                                          {"test": "[t2]", "outcome": "not seen"}])) is None


def test_exploit_needs_tests_on_refinements_and_standing_parts_only():
    run = _run(prove_disprove=True, exploit_split=True)
    from sheldon.methods.sheldon.schemas import ReviseOutSplit  # noqa: PLC0415

    step = prove.adapt(run, Step("exploit", {}, ReviseOutSplit, submit_tool("s", "", ReviseOutSplit), "exploit"))
    form = step.schema
    bad = form(ops=[{"hypothesis": "h1", "op": "refine", "statement": "narrower", "rationale": "o1"}])
    assert "the refinement of h1 has no prover" in step.require(bad)
    split = form(ops=[{"hypothesis": "h1", "op": "split", "parts": [
        {"statement": "part a", "refuted": True, "why": "o2"},
        {"statement": "part b", "prover": "b shows", "disprover": "b absent"}]}])
    assert step.require(split) is None


# ---- filing results ----

@pytest.mark.parametrize(("kind", "outcome", "relation"), [
    ("prover", "seen", "supports"), ("prover", "not seen", "neutral"), ("disprover", "seen", "refutes"),
    ("disprover", "unclear", "neutral")])
def test_a_result_is_filed_as_an_observation_with_its_verdict(kind, outcome, relation):
    run = _run(prove_disprove=True)
    s = run.state
    h = s.add("gene X is the target", "r", "", 1)
    prove.link(run, h, SimpleNamespace(prover="X falls in kd", disprover="X is flat"))
    tid = h.tests[0 if kind == "prover" else 1]
    out = SimpleNamespace(test_results=[SimpleNamespace(test=tid, outcome=outcome, finding="X 10 -> 4", sources=["r3"])])
    ids = prove.file_results(run, out, [], "candidate_analysis")
    o = s.observations[ids[0]]
    assert o.verdicts[h.id]["relation"] == relation and o.sources == ["r3"]
    assert s.tests[tid].status == outcome and s.tests[tid].observations == ids
    assert "not run" not in s.render_hypothesis(h).split(tid)[1].split("\n")[0]


@pytest.mark.parametrize(("outcome", "relation"), [("true", "supports"), ("false", "refutes"), ("unclear", "neutral")])
def test_an_atomic_result_supports_or_refutes(outcome, relation):
    run = _run(atomic=True)
    h = run.state.add("MBNL1 is the knocked-down gene", "r", "", 1)
    prove.link(run, h, _atomic_draft())
    out = SimpleNamespace(test_results=[SimpleNamespace(test=h.tests[0], outcome=outcome, finding="f", sources=[])])
    o = run.state.observations[prove.file_results(run, out, [], "candidate_analysis")[0]]
    assert o.verdicts[h.id]["relation"] == relation


def test_a_revision_without_tests_takes_its_parents_afresh():
    run = _run(prove_disprove=True)
    s = run.state
    h = s.add("gene X is the target", "r", "", 1)
    prove.link(run, h, SimpleNamespace(prover="X falls", disprover="X flat"))
    s.check_test(h.tests[0], "seen", "w", [], 1, "candidate_analysis", [])
    child = s.refine(h, "gene X is the target in kd2", "r", 1)
    prove.link(run, child, SimpleNamespace(prover="", disprover=""), parent=h)
    assert [s.tests[t].text for t in child.tests] == ["X falls", "X flat"]
    assert all(s.tests[t].status == "not run" for t in child.tests)


# ---- arm 2: atomic ----

@pytest.mark.parametrize("text", [DECAY_H4, DECAY_H8, SUPPORT_H3])
def test_the_real_list_hypotheses_are_caught(text):
    assert atomic.several("", text)


@pytest.mark.parametrize("text", ["MBNL1 is the knocked-down gene",
                                  "MBNL1 is the knocked-down gene, read through its target exons",
                                  "Sample_3 comes from a female donor"])
def test_one_thing_passes(text):
    assert atomic.several("MBNL1", text) == ""


def test_atomic_send_backs():
    run = _run(atomic=True)
    p = prove.draft_problem
    assert 'names several things ("ACTB, MBNL1 and ALB")' in p(run, _atomic_draft(statement=DECAY_H4, subject="ACTB"), "hypothesis 2")
    assert "names several things" in p(run, _atomic_draft(subject="ACTB, MBNL1"), "hypothesis 2")
    assert "does not appear in its statement" in p(run, _atomic_draft(subject="QKI"), "hypothesis 2")
    assert "has no false_if" in p(run, _atomic_draft(false_if=""), "hypothesis 2")
    assert p(run, _atomic_draft(), "hypothesis 2") is None
    h = run.state.add("MBNL1 is the knocked-down gene", "r", "", 1)
    prove.link(run, h, _atomic_draft())
    assert f"refine {h.id} instead" in p(run, _atomic_draft(), "hypothesis 2")


def test_explore_sends_a_list_back_and_a_kept_violation_is_logged():
    run = _run(atomic=True)
    step = prove.adapt(run, _step("explore", ExploreOut))
    form = step.schema(hypotheses=[dict(vars(_atomic_draft(statement=DECAY_H4, subject="ACTB")), rationale="r")])
    assert "names several things" in step.require(form)
    h = run.state.add(DECAY_H4, "r", "", 1)
    prove.link(run, h, _atomic_draft(statement=DECAY_H4, subject="ACTB"))
    assert any(k == "atomic.violation" for k, _ in run.events)
    assert h.subject == "ACTB" and run.state.tests[h.tests[0]].kind == "atomic"


# ---- what each stage is told ----

@pytest.mark.parametrize(("params", "head", "line"), [
    ({"prove_disprove": True}, "## Proving and disproving tests", "Prefer hypotheses whose tests have not been run yet."),
    ({"atomic": True}, "## Atomic hypotheses", "Prefer hypotheses whose test has not been run yet.")])
def test_every_stage_gets_its_block(params, head, line):
    run = _run(**params)
    p = render("select", **select_step(run).context)
    text = prove.extend(run, "select", p).user
    assert head in text and line in text and "**Tests so far**" in text
    assert prove.block(run, "plan") == ""


def test_the_hypothesis_shows_its_tests_and_subject():
    run = _run(atomic=True)
    h = run.state.add("MBNL1 is the knocked-down gene", "r", "", 1)
    prove.link(run, h, _atomic_draft())
    shown = run.state.render_hypothesis(h)
    assert "subject: MBNL1" in shown and "[t1] test:" in shown and "not run" in shown


def test_the_tests_survive_a_snapshot():
    run = _run(prove_disprove=True)
    h = run.state.add("claim", "r", "", 1)
    prove.link(run, h, SimpleNamespace(prover="a", disprover="b"))
    back = State.restore(json.loads(json.dumps(run.state.snapshot())))
    assert back.hypotheses[h.id].tests == h.tests and back.tests["t2"].kind == "disprover"


# ---- the whole loop ----

@pytest.mark.parametrize("mode", ["staged", "session"])
@pytest.mark.parametrize("arm", [{"prove_disprove": True}, {"atomic": True}])
async def test_the_loop_runs_with_the_switch_on(mode, arm):
    seen = []
    params = {"denoise": True, "reject": True, "exploit_split": True, "set_aside_cooldown": 0,
              "denoise_after_comparative": True, **arm}
    summary = await smoke.run(mode, params=params,
                              inspect=lambda runs: seen.extend(p.read_text() for p in runs.glob("*/traces/*.jsonl")))
    assert summary["errors"] == 0 and summary["n"] == 3
    assert any('"tests.on"' in t for t in seen)


def test_the_configs():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = Path(__file__).resolve().parents[1] / "configs/biomysterybench"
    one, two = (Config.load(root / f) for f in ("47_prove_disprove.yaml", "48_atomic.yaml"))
    for cfg in (one, two):
        assert cfg.tasks == "recx4bsaa5zoxy3nv,hb028"
        assert cfg.params["prove_disprove"] is True and cfg.params["predictions"] is False
        assert cfg.params["reject"] is True and cfg.params["denoise_after_comparative"] is True
    assert "atomic" not in one.params and two.params["atomic"] is True

