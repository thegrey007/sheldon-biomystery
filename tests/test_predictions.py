"""`predictions: true`: every hypothesis states downstream consequences, and
checks mark them confirmed / contradicted / unclear."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon import smoke
from sheldon.methods.sheldon import assumptions, predictions, stages
from sheldon.methods.sheldon.run import Step
from sheldon.methods.sheldon.schemas import SUBMIT_EXPLORATION, EvidenceOut, ExploreOut, FinalOut, LocalBatchOut
from sheldon.methods.sheldon.state import State
from sheldon.methods.stage import Prompt
from tests.test_sheldon_method import StubRun


def _run(on: bool = True, assume: bool = False, attached: bool = False) -> StubRun:
    run = StubRun({"predictions": on, "assumptions": assume,
                   "observations": "attached" if attached else "shared"})
    stages.configure_observations(run)
    run.round = 1
    return run


def test_augment_adds_predictions_to_claims_and_checks_to_filings():
    explore = predictions.augment(ExploreOut)
    hyp = explore.model_fields["hypotheses"].annotation.__args__[0]
    assert "predictions" in hyp.model_fields
    assert "prediction_checks" in predictions.augment(LocalBatchOut).model_fields
    assert "prediction_checks" in predictions.augment(EvidenceOut).model_fields
    assert predictions.augment(FinalOut) is FinalOut
    assert predictions.augment(ExploreOut) is explore


def test_composes_with_assumptions():
    both = predictions.augment(assumptions.augment(ExploreOut))
    hyp = both.model_fields["hypotheses"].annotation.__args__[0]
    assert {"assumptions", "predictions"} <= set(hyp.model_fields)
    out = both.model_validate({"hypotheses": [{"statement": "X", "rationale": "r"}]})
    assert out.hypotheses[0].predictions == [] and out.hypotheses[0].assumptions == []


def test_off_leaves_the_step_and_prompt_alone():
    run = _run(on=False)
    step = Step("explore", {}, ExploreOut, SUBMIT_EXPLORATION, "explore")
    assert predictions.adapt(run, step) is step
    p = Prompt(system="s", user="u")
    assert predictions.extend(run, "explore", p) is p


def test_link_check_and_render():
    run = _run()
    s = run.state
    h1 = s.add("Claim A is the answer", "", "", 1)
    h2 = s.add("Claim B is the answer", "", "", 1)
    assert predictions.link(run, h1, ["If A, then X rises; if B, X stays flat", "p1 repeated"]) == ["p1"]
    assert predictions.link(run, h2, ["If B, then Y falls; if A, Y stays flat"]) == ["p2"]
    check = SimpleNamespace(prediction="p2", status="contradicted", why="flat: x0.98", sources=["r4"])
    assert predictions.file_checks(run, [check], [], "candidate_analysis") == ["p2:contradicted"]
    assert s.predictions["p2"].status == "contradicted"
    assert "contradicted (round 1: flat: x0.98)" in s.render_hypothesis(h2)
    ledger = s.render_predictions()
    assert "h1:" in ledger and "unchecked" in ledger
    back = State.restore(s.snapshot())
    assert back.predictions["p2"].status == "contradicted" and back.hypotheses["h1"].predictions == ["p1"]


def test_unknown_ids_are_ignored():
    run = _run()
    assert predictions.file_checks(run, [SimpleNamespace(prediction="p9", status="confirmed", why="",
                                                         sources=[])], [], "x") == []


def test_attached_plain_shows_predictions():
    run = _run(attached=True)
    s = run.state
    h = s.add("Claim A", "", "", 1)
    predictions.link(run, h, ["If A, then X rises"])
    assert "predicts [p1] If A, then X rises -- unchecked" in s.render_attached_plain(h)


def test_each_deciding_stage_gets_its_instruction():
    run = _run()
    for tag in ("explore", "select", "candidate_analysis.batch.1", "comparative_analysis", "exploit", "finalize"):
        assert "## Predictions" in predictions.extend(run, tag, Prompt(system="", user="u")).user
    assert predictions.extend(run, "plan", Prompt(system="", user="u")).user == "u"


def test_the_offline_pipeline_runs_with_the_switch_on():
    for mode in ("staged", "session"):
        res = asyncio.run(smoke.run(mode, params={"predictions": True, "assumptions": True}))
        assert res["errors"] == 0 and res["score"] == 1.0 and res["n"] == 3
