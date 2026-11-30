"""`assumptions: true`: hypotheses carry their premises, observations name the
ones their reading rests on, and checks set a premise's status."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon import smoke
from sheldon.methods.sheldon import assumptions, stages
from sheldon.methods.sheldon.run import Step
from sheldon.methods.sheldon.schemas import (
    SUBMIT_EXPLORATION,
    EvidenceOut,
    ExploreOut,
    FinalOut,
    LocalBatchOut,
    ReviseOut,
)
from sheldon.methods.sheldon.state import State
from sheldon.methods.stage import Prompt
from tests.test_sheldon_method import StubRun


def _run(on: bool = True, attached: bool = False) -> StubRun:
    run = StubRun({"assumptions": on, "observations": "attached" if attached else "shared"})
    stages.configure_observations(run)
    run.round = 1
    return run


def test_augment_adds_the_fields_where_they_belong_and_only_there():
    explore = assumptions.augment(ExploreOut)
    hyp = explore.model_fields["hypotheses"].annotation.__args__[0]
    assert "assumptions" in hyp.model_fields
    batch = assumptions.augment(LocalBatchOut)
    assert "assumption_checks" in batch.model_fields
    obs = batch.model_fields["observations"].annotation.__args__[0]
    assert "rests_on" in obs.model_fields
    res = batch.model_fields["results"].annotation.__args__[0]
    assert "assumptions" in res.model_fields  # a revision may change its premises
    assert "assumption_checks" in assumptions.augment(EvidenceOut).model_fields
    op = assumptions.augment(ReviseOut).model_fields["ops"].annotation.__args__[0]
    assert "assumptions" in op.model_fields
    assert assumptions.augment(FinalOut) is FinalOut
    assert assumptions.augment(ExploreOut) is explore  # one class per model


def test_the_augmented_schema_still_parses_a_reply_without_the_new_fields():
    explore = assumptions.augment(ExploreOut)
    out = explore.model_validate({"hypotheses": [{"statement": "X", "rationale": "r"}]})
    assert out.hypotheses[0].assumptions == []


def test_off_leaves_the_step_and_prompt_alone():
    run = _run(on=False)
    step = Step("explore", {}, ExploreOut, SUBMIT_EXPLORATION, "explore")
    assert assumptions.adapt(run, step) is step
    p = Prompt(system="s", user="u")
    assert assumptions.extend(run, "explore", p) is p


def test_shared_premises_fold_into_one_entry_and_ids_are_reused():
    run = _run()
    s = run.state
    h1 = s.add("Claim A is the answer", "", "", 1)
    h2 = s.add("Claim B is the answer", "", "", 1)
    assumptions.link(run, h1, ["Exactly one factor was changed", "The answer is the strongest signal"])
    assumptions.link(run, h2, ["exactly one factor was changed.", "a2", "[a2] repeated id"])
    assert h1.assumptions == ["a1", "a2"]
    assert h2.assumptions == ["a1", "a2"]
    assert len(s.assumptions) == 2
    ledger = s.render_assumptions()
    assert "SHARED by every live hypothesis" in ledger
    text = s.render_hypothesis(h1)
    assert "assumes:" in text and "also under h2" in text


def test_checks_set_status_and_refinements_inherit_premises():
    run = _run()
    s = run.state
    h = s.add("Claim B is the answer", "", "", 1)
    assumptions.link(run, h, ["Exactly one factor was changed"])
    check = SimpleNamespace(assumption="a1", status="fails", why="four factors moved by 55-61%",
                            sources=["r3"])
    assert assumptions.file_checks(run, [check], [], "comparative_analysis") == ["a1:fails"]
    assert s.assumptions["a1"].status == "fails"
    assert "fails (round 1: four factors" in s.render_hypothesis(h)
    child = s.refine(h, "Two factors were changed: A and C", "a1 failed", 1)
    assumptions.link(run, child, ["A and C both move by the same share"])
    assert child.assumptions == ["a1", "a2"]


def test_unknown_ids_are_ignored_in_checks_and_rests_on():
    run = _run()
    assert assumptions.file_checks(run, [SimpleNamespace(assumption="a9", status="holds", why="",
                                                         sources=[])], [], "x") == []
    assert assumptions.rests_on(run, SimpleNamespace(rests_on=["a9"])) == []


def test_attached_observations_show_what_they_rest_on_but_no_verdict():
    run = _run(attached=True)
    s = run.state
    h = s.add("Claim B", "", "", 1)
    assumptions.link(run, h, ["Exactly one factor was changed"])
    draft = SimpleNamespace(content="B moves 61%", region="", sources=["r1"], rests_on=["a1"],
                            verdicts=[SimpleNamespace(hypothesis="h1", relation="supports", why="top")])
    stages.file_observations(run, [draft], [], "local", "h1")
    text = s.render_hypothesis(h)
    assert "rests on a1" in text and "supports" not in text


def test_snapshot_keeps_the_ledger():
    run = _run()
    s = run.state
    h = s.add("Claim B", "", "", 1)
    assumptions.link(run, h, ["Exactly one factor was changed"])
    back = State.restore(s.snapshot())
    assert back.assumptions["a1"].text == "Exactly one factor was changed"
    assert back.hypotheses["h1"].assumptions == ["a1"]


def test_each_deciding_stage_gets_its_instruction_and_the_ledger():
    run = _run()
    for tag in ("explore", "select", "candidate_analysis.batch.1", "comparative_analysis", "exploit", "finalize"):
        text = assumptions.extend(run, tag, Prompt(system="", user="u")).user
        assert "## Assumptions" in text and "**Ledger**" in text
    assert assumptions.extend(run, "plan", Prompt(system="", user="u")).user == "u"


def test_the_offline_pipeline_runs_with_the_switch_on():
    for mode in ("staged", "session"):
        res = asyncio.run(smoke.run(mode, params={"assumptions": True}))
        assert res["errors"] == 0 and res["score"] == 1.0 and res["n"] == 3
