"""The hand-in check end to end: a real stage call (`staged` -> `ask` -> the
toolloop engine -> `converse`) on a scripted model, and the state the round
is left in. Each case is one way the BMB arm runs lost a test; each is run
with `handin_checks` on (the work is kept) and off (it is lost, as before)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from sheldon import smoke
from sheldon.core.budget import Budget
from sheldon.core.llm import FakeLLM
from sheldon.core.probes import CallableProbe, ProbeResult, ProbeSet
from sheldon.core.types import RunContext
from sheldon.engines.toolloop.engine import ToolLoopEngine
from sheldon.methods.sheldon import candidate_analysis
from sheldon.methods.sheldon.run import Run

SUBMIT = "submit_local_batch"


class FlowRun(Run):
    """An unscored run (BMB-like) whose stages really call the scripted model."""

    def __init__(self, responder, params: dict[str, Any], budget: Budget | None = None):
        self.events: list[tuple[str, dict]] = []

        async def shell(argument: str = "") -> ProbeResult:
            return ProbeResult(summary=f"ran {argument}: gene A is down 2.3x")

        ctx = RunContext(
            llm=FakeLLM(model="fake", tool_responder=responder),
            budget=budget or Budget(max_usd=None, max_calls=None),
            trace=SimpleNamespace(log=lambda kind, **kw: self.events.append((kind, kw))),
            benchmark=SimpleNamespace(),
            tools=ProbeSet([CallableProbe("run_shell", "run a command", shell)]),
            engine=ToolLoopEngine(),
        )
        p = {"candidate_analysis_batch": True, **params}
        super().__init__(ctx=ctx, task=SimpleNamespace(id="t", question="q"),
                         param=lambda k, d=None: p.get(k, d))
        self.round = 1

    def executable(self) -> str:
        return ""

    def scored(self) -> bool:
        return False

    def objective(self) -> str:
        return ""

    def workspace(self) -> str:
        return ""

    def situation(self) -> str:
        return "the task"

    def has_tools(self) -> bool:
        return True


def _form(*ids: str, wrap: bool = False) -> dict[str, Any]:
    form = {"results": [{"hypothesis": h, "notes": "checked", "done": True} for h in ids],
            "observations": [{"content": "gene A is down 2.3x",
                              "verdicts": [{"hypothesis": h, "relation": "supports", "why": "drop"} for h in ids]}]}
    return {"parameter": form} if wrap else form


async def _round(responder, checks: bool, budget: Budget | None = None):
    run = FlowRun(responder, {"handin_checks": checks}, budget)
    a = run.state.add("claim a", "why", "r", 1)
    b = run.state.add("claim b", "why", "r", 1)
    await candidate_analysis.run_all(run, [a.id, b.id])
    kinds = [k for k, _ in run.events]
    handins = [kw["events"] for k, kw in run.events if k == "handin"]
    return run, a, b, kinds, handins


def _shell_then(after):
    """Run one command, then do whatever `after(prompt)` says."""
    def responder(prompt, tools):
        if "ran " not in prompt and "Not recorded" not in prompt and "without calling" not in prompt \
                and "No more tool calls" not in prompt:
            return {"name": "run_shell", "input": {"argument": "count"}}
        return after(prompt)
    return responder


@pytest.mark.parametrize("checks", [True, False])
async def test_a_test_that_stops_talking_is_nudged_and_kept(checks):
    def after(prompt):
        return {"name": SUBMIT, "input": _form("h1", "h2")} if "without calling" in prompt else None

    run, a, b, kinds, handins = await _round(_shell_then(after), checks)
    if checks:
        assert handins == [["nudged"]] and a.status == b.status == "tested"
        assert len(run.state.observations) == 1
    else:  # the old path: rebuilt from notes, nothing judged
        assert a.status == b.status == "pending" and kinds.count("candidate_analysis.unjudged") == 2


@pytest.mark.parametrize("checks", [True, False])
async def test_a_claim_left_without_a_verdict_is_sent_back(checks):
    def after(prompt):
        return {"name": SUBMIT, "input": _form("h1", "h2") if "Not recorded" in prompt else _form("h1")}

    run, a, b, kinds, handins = await _round(_shell_then(after), checks)
    assert a.status == "tested"
    if checks:
        assert handins == [["rejected"]] and b.status == "tested"
    else:
        assert b.status == "pending" and "candidate_analysis.unjudged" in kinds


@pytest.mark.parametrize("checks", [True, False])
async def test_a_wrapped_form_is_read(checks):
    run, a, b, kinds, _ = await _round(_shell_then(lambda p: {"name": SUBMIT, "input": _form("h1", "h2", wrap=True)}),
                                       checks)
    if checks:
        assert a.status == b.status == "tested"
    else:
        assert a.status == b.status == "pending"


@pytest.mark.parametrize("checks", [True, False])
async def test_a_test_the_budget_cuts_off_submits_in_its_closing_turn(checks):
    def responder(prompt, tools):
        if "No more tool calls" in prompt:
            return {"name": SUBMIT, "input": _form("h1", "h2")}
        return {"name": "run_shell", "input": {"argument": "count"}}

    budget = Budget(max_usd=None, max_calls=3)
    run, a, b, kinds, handins = await _round(responder, checks, budget)
    if checks:
        assert handins == [["closed"]] and a.status == b.status == "tested"
        assert budget.spent.calls == 4  # one call past the cap, no more
    else:
        assert a.status == b.status == "pending" and budget.spent.calls == 3


# ---- the whole loop, session mode, with a fault in round 1's explore ----

_SCRIPTED_TOOLS_FOR = smoke.scripted_tools_for


def _faulty_tools(tag: str):
    """The smoke script, but round 1's explore first hands in regions only."""
    base = _SCRIPTED_TOOLS_FOR(tag)

    def responder(prompt, tools):
        step = base(prompt, tools)
        if (step and step["name"] == "submit_exploration" and "**Current hypotheses**" not in prompt
                and "Not recorded" not in prompt and step["input"].get("hypotheses")):
            return {"name": "submit_exploration",
                    "input": {k: v for k, v in step["input"].items() if k != "hypotheses"}}
        return step
    return responder


async def test_a_round_one_explore_without_hypotheses_is_sent_back_once(monkeypatch):
    monkeypatch.setattr(smoke, "scripted_tools_for", _faulty_tools)
    seen: dict[str, list] = {}

    def inspect(runs: Path) -> None:
        for t in runs.glob("*/traces/*.jsonl"):
            ev = [json.loads(line) for line in t.read_text().splitlines() if line.strip()]
            seen[t.stem] = [(e["kind"], e.get("events")) for e in ev
                            if e.get("kind") in ("handin", "session.resubmit")]

    summary = await smoke.run("session", params={}, inspect=inspect)
    assert summary["score"] == 1.0 and summary["errors"] == 0
    assert seen and all(("handin", ["rejected"]) in v for v in seen.values())
    assert not any(k == "session.resubmit" for v in seen.values() for k, _ in v)  # not asked a third time
