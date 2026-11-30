"""`denoise`: a control analysis for each observation of the round that supports or refutes a claim; `tag` writes
the result on the observation, `demote` also makes a not-robust one neutral; off by default."""

from types import SimpleNamespace

import pytest

from sheldon.methods.sheldon import stages
from sheldon.methods.sheldon.schemas import ControlResult, ControlsOut
from tests.test_restore_refined_parent import Trace
from sheldon.methods.sheldon.state import State


def fake_run(**params):
    state = State()
    h = state.add("Gene A is the marker", "r", "", 1)
    old = state.observe("A is up 2x in round 1", "", [], 1, "local", [{"hypothesis": h.id, "relation": "supports"}])
    up = state.observe("A is up 3x", "", [], 2, "local", [{"hypothesis": h.id, "relation": "supports", "why": "w"}])
    down = state.observe("A falls in group 2", "", [], 2, "global_test", [{"hypothesis": h.id, "relation": "refutes"}])
    plain = state.observe("The file has 12 samples", "", [], 2, "global_test", [{"hypothesis": h.id, "relation": "neutral"}])
    run = SimpleNamespace(state=state, round=2, param=lambda k, d=None: params.get(k, d),
                          ctx=SimpleNamespace(trace=Trace()))
    return run, h, old, up, down, plain


def answer(*pairs):
    return ControlsOut(controls=[ControlResult(observation=o, control="shuffled labels", result=r, detail="p=0.4")
                                 for o, r in pairs])


def test_targets_are_this_rounds_verdicts_only():
    run, _h, _old, up, down, _plain = fake_run(denoise="tag", denoise_max_observations=8)
    assert stages.denoise_targets(run) == [up.id, down.id]
    run2, *_ = fake_run(denoise="tag", denoise_max_observations=1)
    assert stages.denoise_targets(run2) == [up.id]


def test_demote_turns_a_not_robust_observation_neutral():
    run, h, _old, up, down, _plain = fake_run(denoise="demote")
    targets = stages.denoise_targets(run)
    got = stages.apply_denoise(run, answer((up.id, "robust"), (down.id, "not_robust")), targets)
    assert got == {up.id: "robust", down.id: "not_robust"}
    assert up.verdicts[h.id]["relation"] == "supports" and "[control: robust; p=0.4]" in up.content
    assert down.verdicts[h.id]["relation"] == "neutral" and "was refutes" in down.verdicts[h.id]["why"]
    assert stages.denoise_targets(run) == []


def test_tag_keeps_every_verdict():
    run, h, _old, up, down, _plain = fake_run(denoise="tag")
    stages.apply_denoise(run, answer((down.id, "not_robust"), ("o99", "robust")), stages.denoise_targets(run))
    assert down.verdicts[h.id]["relation"] == "refutes" and "[control: not robust; p=0.4]" in down.content
    assert "[control:" not in up.content


def test_off_by_default_and_unknown_mode_stops():
    run, *_ = fake_run()
    assert stages.denoise_mode(run) == "off"
    with pytest.raises(ValueError):
        stages.denoise_mode(fake_run(denoise="strict")[0])


def test_prompt_renders_the_targets():
    from sheldon.methods.sheldon import prompts

    run, _h, _old, up, down, _plain = fake_run(denoise="tag")
    run.base_context = lambda: {"situation": "Find the marker gene."}
    step = stages.denoise_step(run, [up.id, down.id])
    got = prompts.render(step.template, **step.context)
    assert "A is up 3x" in got.user and "A falls in group 2" in got.user and "Gene A is the marker" in got.user
    assert "round 1" not in got.user
