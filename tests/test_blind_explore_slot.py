"""`blind_explore_slot`: from round 2, one more hypothesis from a call that sees no verdicts or statuses; it is
tested beside select's choice; off by default."""

from types import SimpleNamespace

from sheldon.methods.sheldon import prompts, stages
from sheldon.methods.sheldon.schemas import ExploreRegionOut, HypothesisDraft
from sheldon.methods.sheldon.state import PENDING, State
from tests.test_restore_refined_parent import Trace


def fake_run(round_i=2, **params):
    state = State()
    h = state.add("Sample 3 is the tumour", "r", "", 1)
    state.shelve(h, "refuted by o1", 1)
    state.observe("Sample 3 has low MKI67", "", [], 1, "local", [{"hypothesis": h.id, "relation": "refutes",
                                                                 "why": "proliferation marker absent"}])
    run = SimpleNamespace(state=state, round=round_i, param=lambda k, d=None: params.get(k, d),
                          ctx=SimpleNamespace(trace=Trace()), base_context=lambda: {"situation": "Which sample?",
                                                                                     "seed": "", "tools": True})
    return run, h


def test_prompt_shows_statements_and_facts_without_verdicts():
    run, h = fake_run(blind_explore_slot=True)
    step = stages.explore_blind_step(run)
    got = prompts.render(step.template, **step.context)
    assert "Sample 3 is the tumour" in got.user and "Sample 3 has low MKI67" in got.user
    for hidden in ("refutes", "proliferation marker absent", "shelved", "refuted by o1", h.id):
        assert hidden not in got.user


def test_new_claim_is_filed_pending_and_duplicate_is_not():
    run, _h = fake_run(blind_explore_slot=True)
    new = stages.apply_explore_blind(run, ExploreRegionOut(hypothesis=HypothesisDraft(statement="Sample 7 is the tumour")))
    assert run.state.hypotheses[new].status == PENDING
    assert stages.apply_explore_blind(run, ExploreRegionOut(hypothesis=HypothesisDraft(statement="Sample 3 is the tumour"))) is None


def test_off_by_default_and_not_in_round_1():
    assert not stages.blind_explore_on(fake_run()[0])
    assert not stages.blind_explore_on(fake_run(round_i=1, blind_explore_slot=True)[0])
    assert stages.blind_explore_on(fake_run(round_i=2, blind_explore_slot=True)[0])
