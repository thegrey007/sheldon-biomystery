"""A small SHELDON run state and the rendering of every stage prompt from it, for tests of the prompt options."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

from sheldon.core.probes import ProbeResult, ProbeSet, Retrieval
from sheldon.core.types import Task
from sheldon.methods.sheldon import candidate_analysis, stages
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.run import Run, Step
from sheldon.methods.sheldon.schemas import ObservationDraft, VerdictDraft
from sheldon.methods.sheldon.session import Session
from sheldon.methods.sheldon.state import State

QUESTION = "Which gene explains the change in expression?"
ANSWER_FORMAT = "Answer with one gene symbol, then one sentence."

#: observations as a stage submits them: a finding judged against two hypotheses, one against one, one with no verdict
DRAFTS = [
    ObservationDraft(
        content="Gene A is up 3 fold in treated samples.", region="expression", sources=["r1"],
        verdicts=[VerdictDraft(hypothesis="h1", relation="supports", why="same direction"),
                  VerdictDraft(hypothesis="h2", relation="refutes", why="opposite direction")]),
    ObservationDraft(
        content="Gene B has no reads in sample 4.", region="coverage", sources=["r2"],
        verdicts=[VerdictDraft(hypothesis="h2", relation="neutral", why="sample dropped")]),
    ObservationDraft(content="The control group has 3 samples.", region="design", sources=[]),
]


class FakeBenchmark(SimpleNamespace):
    def situation(self, task: Task) -> str:
        return task.question


def build_state(observed: bool = True) -> State:
    s = State()
    s.region_limit = 4
    s.add_region("h", "mechanism", "regulation", "a change in regulation", 1)
    s.add_region("h", "mechanism", "mutation", "a change in sequence", 1)
    s.add_region("o", "where", "expression", "expression values", 1)
    s.add_region("o", "where", "coverage", "read coverage", 1)
    h1 = s.add("Gene A is the cause.", "It is up in treated samples.", "regulation", 1)
    h2 = s.add("Gene B is the cause.", "It lacks reads.", "mutation", 1)
    s.add("Gene C is the cause.", "It sits near the locus.", "mutation", 2)
    h4 = s.add("Gene D is the cause.", "It was proposed late.", "regulation", 2)
    h1.scores, h1.artifact, h1.metrics, h1.notes = [0.4, 0.6], "work/h1.py", {"recall": 0.5}, "built a table"
    h2.scores = [0.5]
    s.tested(h1, 1)
    s.tested(h2, 1)
    s.shelve(h4, "not selected in round 2", 2)
    s.tested_by_round = {1: ["h1", "h2"]}
    if not observed:
        return s
    s.observe("Gene A is up 3 fold in treated samples.", "expression", ["r1"], 1, "local", [
        {"hypothesis": "h1", "relation": "supports", "why": "same direction"},
        {"hypothesis": "h2", "relation": "refutes", "why": "opposite direction"}])
    s.observe("Gene B has no reads in sample 4.", "coverage", ["r2"], 1, "global_test", [
        {"hypothesis": "h2", "relation": "neutral", "why": "sample dropped"}])
    s.observe("Gene C lies 2 kb from the locus.", "expression", ["r3"], 2, "local", [
        {"hypothesis": "h1", "relation": "supports", "why": "adjacent"}])
    return s


def build_run(observed: bool = True, **params: Any) -> Run:
    """A round-2 run; `observed=False` leaves the state with no observations, for options that file them."""
    record = [
        Retrieval("r1", SimpleNamespace(name="query_counts"), {"gene": "A"},
                  ProbeResult("3 rows for gene A", evidence=[{"gene": "A", "fold": 3.0}])),
        Retrieval("r2", SimpleNamespace(name="query_counts"), {"gene": "B"},
                  ProbeResult("1 row for gene B", evidence=[{"gene": "B", "reads": 0}])),
    ]
    tools = ProbeSet(record=record)
    tools.add(SimpleNamespace(name="query_counts", cwd=""))
    ctx = SimpleNamespace(
        benchmark=FakeBenchmark(answer_format=ANSWER_FORMAT), tools=tools, params=params,
        get_engine=lambda: SimpleNamespace(), trace=SimpleNamespace(log=lambda *_a, **_k: None),
    )
    task = Task(id="t1", benchmark="b", question=QUESTION, answer=None)
    run = Run(ctx=ctx, task=task, param=lambda key, default=None: params.get(key, default),
              state=build_state(observed), round=2)
    return run


def configure(run: Run) -> None:
    """Checks the options of the run's params and applies them to its state, as the method does."""
    stages.configure_options(run)


def local_step(run: Run) -> Step:
    h = run.state.hypotheses["h2"]
    return candidate_analysis.local_step(
        run, h, iteration=2, scored=True, cap=3, target="", base="", base_from="", repair="",
        previous=[{"iteration": 1, "score": 0.5, "file_path": "", "notes": "first try"}])


def prompt_of(step: Step) -> dict[str, str]:
    prompt = render(step.template, **{**step.context, "tools": True})
    return {"system": prompt.system, "user": prompt.user}


def stage_prompts(run: Run) -> dict[str, dict[str, str]]:
    """Every stage prompt of a round-2 state, by name; the session prompts follow an explore turn."""
    out = {
        "merge_regions": prompt_of(stages.merge_step(run, ["h", "o"])),
        "explore": prompt_of(stages.explore_step(run)),
        "select": prompt_of(stages.select_step(run)),
        "candidate_analysis": prompt_of(local_step(run)),
        "comparative_analysis": prompt_of(stages.comparative_analysis_step(run)),
        "round_check": prompt_of(stages.round_check_step(run, "Gene A")),
        "exploit": prompt_of(stages.exploit_step(run)),
        "finalize": prompt_of(stages.final_step(run)),
    }
    session = Session(run)
    out["session"] = {"system": session.system, "user": ""}
    session.seen_all()
    run.state.observe("Gene D has an unusual isoform.", "expression", ["r1"], 2, "local",
                      [{"hypothesis": "h1", "relation": "refutes", "why": "wrong isoform"}])
    out["session_select"] = prompt_of(session.select_step())
    out["session_comparative_analysis"] = prompt_of(session.comparative_analysis_step())
    out["session_exploit"] = prompt_of(session.exploit_step())
    return out


def filed_state(run: Run) -> str:
    """The state after a stage files `DRAFTS`, as the snapshot's text."""
    run.ctx.trace = SimpleNamespace(log=lambda *_a, **_k: None)
    stages.file_observations(run, DRAFTS, [], "global_test", "h1")
    return json.dumps(run.state.snapshot(), sort_keys=True, indent=1)
