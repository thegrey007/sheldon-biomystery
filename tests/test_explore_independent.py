"""`explore_independent`: round 1 maps only, and each hypothesis comes from its own call that sees one region."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon.core.types import Usage
from sheldon.methods.sheldon import loop, stages
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import ExploreRegionOut, HypothesisDraft
from sheldon.methods.sheldon.state import PENDING, State


def make_run(round_i=1, **params):
    state = State()
    for axis, name in (("mechanism", "contamination"), ("mechanism", "label swap")):
        state.add_region("h", axis, name, f"answers of the kind {name}", 1)
    events = []
    ctx = SimpleNamespace(trace=SimpleNamespace(log=lambda kind, **kw: events.append((kind, kw))))
    run = SimpleNamespace(state=state, round=round_i, ctx=ctx, param=lambda k, d=None: params.get(k, d),
                          base_context=lambda: {"situation": "Which sample?", "tools": False, "executable": "",
                                                "seed": ""})
    return run, events


def explore_text(n):
    prompt = render("explore", situation="Which sample?", first=True, n=n, map_regions=3, limit=None,
                    o_space=True, tools=False, rules=[], full=[], seed="")
    return prompt.system if hasattr(prompt, "system") else str(prompt)


def test_map_only_text_when_no_hypotheses_asked():
    assert "Map only" in explore_text(0) and "Propose 0 hypotheses" not in explore_text(0)
    assert "Map only" not in explore_text(3) and "Propose 3 hypotheses" in explore_text(3)


def test_only_round_1_and_only_when_asked():
    assert stages.explore_independent(make_run(1, explore_independent=True)[0])
    assert not stages.explore_independent(make_run(2, explore_independent=True)[0])
    assert not stages.explore_independent(make_run(1)[0])


def test_picks_cycle_through_the_map():
    run, _ = make_run(1, explore_independent=True, n_initial=3)
    assert stages.explore_region_picks(run) == ["contamination", "label swap", "contamination"]


def test_region_prompt_names_the_region_only():
    run, _ = make_run(1, explore_independent=True)
    step = stages.explore_region_step(run, "label swap")
    assert "label swap (axis: mechanism)" in step.context["region"]
    prompt = render(step.template, **{**step.context, "tools": False})
    assert "label swap" in str(prompt.user if hasattr(prompt, "user") else prompt)


def test_regions_file_one_hypothesis_each_and_survive_one_exception(monkeypatch):
    run, events = make_run(1, explore_independent=True, n_initial=3)
    answers = iter(["Sample 2 is contaminated", RuntimeError("cli"), "Samples 4 and 5 are swapped"])

    async def staged(_run, step):
        a = next(answers)
        if isinstance(a, Exception):
            raise a
        out = ExploreRegionOut(hypothesis=HypothesisDraft(statement=a, rationale="r"))
        return SimpleNamespace(parsed=out, usage=Usage(calls=1))

    monkeypatch.setattr(loop, "staged", staged)
    usage = asyncio.run(loop.explore_regions(run))
    assert sorted(h.statement for h in run.state.of(PENDING)) == ["Sample 2 is contaminated",
                                                                   "Samples 4 and 5 are swapped"]
    assert usage.calls == 2
    kind, kw = events[-1]
    assert kind == "explore_region.done" and kw["added"][1] is None and kw["failed"] == ["label swap: RuntimeError"]
