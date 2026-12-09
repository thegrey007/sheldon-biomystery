"""`analyses_seed`: independent analyses before round 1, whose candidate answers become pending hypotheses."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon.core.types import Task, Usage
from sheldon.methods.sheldon import analyses
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.run import Asked, Run
from sheldon.methods.sheldon.schemas import AnalysesPoolOut, HypothesisDraft, ReadingsOut
from sheldon.methods.sheldon.state import PENDING

REPORT = """## Data
two files
## Leading answer
SBS5 under the per-sample mean
## Strongest rival
SBS3 under the pooled count
## Deciding computation
pooled vs per-sample"""


def _run(**params):
    events: list[tuple[str, dict]] = []
    ctx = SimpleNamespace(trace=SimpleNamespace(log=lambda kind, **kw: events.append((kind, kw))),
                          budget=SimpleNamespace(ok=lambda: True), benchmark=SimpleNamespace(), tools=None,
                          get_engine=lambda: SimpleNamespace())
    run = Run(ctx=ctx, task=Task(id="t", benchmark="b", question="Which signature?", answer=None),
              param=lambda k, d=None: params.get(k, d))
    return run, events


def _seeded(monkeypatch, pool, readings=None, reports=(REPORT, REPORT, "")):
    prompts: list[str] = []
    steps: list[str] = []
    replies = iter(reports)

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append(prompt)
        return next(replies), Usage(calls=1)

    async def fake_staged(run, step, tools=None):
        steps.append(step.tag)
        if step.tag == "analyses_readings":
            return Asked(ReadingsOut(readings=readings or []), Usage(calls=1))
        return Asked(AnalysesPoolOut(candidates=pool), Usage(calls=1))

    monkeypatch.setattr(analyses, "ask", fake_ask)
    monkeypatch.setattr(analyses, "staged", fake_staged)
    return prompts, steps, fake_staged


def test_pool_candidates_become_pending_round1_hypotheses(monkeypatch):
    pool = [HypothesisDraft(statement=f"The answer is S{i}", rationale="analysis 1 lead") for i in range(6)]
    prompts, steps, _ = _seeded(monkeypatch, pool)
    run, events = _run(analyses_seed=True)
    usage = asyncio.run(analyses.seed(run))
    pending = run.state.of(PENDING)
    assert [h.statement for h in pending] == [f"The answer is S{i}" for i in range(4)]
    assert all(h.born == 1 for h in pending) and run.analyses_seeded == [h.id for h in pending]
    assert len(prompts) == 3 and steps == ["analyses_pool"] and usage.calls == 4
    assert ("angle_1/" in prompts[0]) and ("angle_3/" in prompts[2])
    seeded = [kw for kind, kw in events if kind == "analyses.seeded"][0]
    assert seeded["source"] == "pool" and seeded["offered"] == 6
    assert analyses.seeded_statements(run) == [h.statement for h in pending]


def test_an_empty_pool_falls_back_to_the_report_headings(monkeypatch):
    _seeded(monkeypatch, [])
    run, events = _run(analyses_seed=True)
    asyncio.run(analyses.seed(run))
    assert [h.statement for h in run.state.of(PENDING)] == ["SBS5 under the per-sample mean",
                                                            "SBS3 under the pooled count"]
    assert [kw for kind, kw in events if kind == "analyses.seeded"][0]["source"] == "headings"


def test_readings_and_kinds_first_reach_only_the_asked_analyses(monkeypatch):
    prompts, steps, _ = _seeded(monkeypatch, [HypothesisDraft(statement="x")],
                                readings=["pooled count", "per-sample mean"])
    run, _events = _run(analyses_seed=True, analyses_readings=True, analyses_kinds_first=3,
                        analyses_answer_rules=True)
    asyncio.run(analyses.seed(run))
    assert steps == ["analyses_readings", "analyses_pool"]
    assert all("- per-sample mean" in p and "None of them is chosen" in p for p in prompts)
    assert all("Never answer that it cannot be determined" in p for p in prompts)
    assert ["at least four candidate answers" in p for p in prompts] == [False, False, True]


def test_defaults_add_no_readings_kinds_or_rules(monkeypatch):
    prompts, steps, _ = _seeded(monkeypatch, [HypothesisDraft(statement="x")])
    run, _events = _run(analyses_seed=True)
    asyncio.run(analyses.seed(run))
    assert steps == ["analyses_pool"]
    assert not any("None of them is chosen" in p or "at least four candidate" in p
                   or "cannot be determined" in p for p in prompts)


def test_heading_candidates_reads_leads_then_rivals_without_repeats():
    other = REPORT.replace("SBS5 under the per-sample mean", "SBS1")
    assert analyses.heading_candidates([REPORT, other, ""]) == [
        "SBS5 under the per-sample mean", "SBS1", "SBS3 under the pooled count"]


def _explore(analysed):
    base = dict(situation="Which signature?", tools=True, executable="", seed="", first=True, n=3, map_regions=3,
                limit=0, o_space=True, rules=[], full=[], h_regions="", o_regions="", hypotheses="",
                observations="", evidence="", eligible="", distinct="")
    if analysed is not None:
        base["analysed"] = analysed
    return render("explore", **base)


def test_round1_explore_lists_the_held_candidates_only_when_seeded():
    shown = _explore(["SBS5", "SBS3"])
    assert "**Candidate answers already held**" in shown.user and "- SBS3" in shown.user
    assert "Do not propose them again" in shown.system
    for prompt in (_explore([]), _explore(None)):
        assert "already held" not in prompt.user + prompt.system


def test_loop_runs_the_analyses_only_when_asked(monkeypatch):
    from tests.test_fallback_direct import KEPT, run_loop

    seeds: list[str] = []

    async def seed(_run):
        seeds.append("seed")
        return Usage(calls=1)

    monkeypatch.setattr(analyses, "seed", seed)
    run_loop(monkeypatch, KEPT, rounds=1, analyses_seed=True)
    assert seeds == ["seed"]
    run_loop(monkeypatch, KEPT, rounds=1)
    assert seeds == ["seed"]


def test_the_check_sees_every_hypothesis_and_report_and_changes_none(monkeypatch):
    prompts: list[str] = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append(prompt)
        return "Best-supported answer: SBS3", Usage(calls=1)

    monkeypatch.setattr(analyses, "ask", fake_ask)
    run, events = _run(check_before_finalize=True)
    kept = run.state.add("The answer is SBS5", "lead", "", 1)
    shelved = run.state.add("The answer is SBS3", "rival", "", 1)
    run.state.shelve(shelved, "refuted on a side detail", 2)
    run.analyses_reports = [REPORT]
    before = {h.id: (h.status, h.statement) for h in run.state.hypotheses.values()}
    usage = asyncio.run(analyses.check(run))
    assert usage.calls == 1 and run.check_report == "Best-supported answer: SBS3"
    assert "The answer is SBS3" in prompts[0] and "The answer is SBS5" in prompts[0] and "angle_1" in prompts[0]
    assert {h.id: (h.status, h.statement) for h in run.state.hypotheses.values()} == before
    assert kept.status == PENDING and [k for k, _ in events] == ["check_before_finalize"]


def test_finalize_shows_the_check_report_only_when_there_is_one():
    from sheldon.methods.sheldon import stages

    run, _events = _run()
    run.state.add("The answer is SBS5", "lead", "", 1)
    plain = render("finalize", **stages.final_step(run).context)
    assert "Check analysis after the last round" not in plain.user + plain.system
    run.check_report = "Computations: pooled SBS3 35%"
    shown = render("finalize", **stages.final_step(run).context)
    assert "**Check analysis after the last round**" in shown.user and "pooled SBS3 35%" in shown.user
    assert "It removed no" in shown.system
