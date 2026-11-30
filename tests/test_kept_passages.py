"""The plan stage keeps the benchmark's kept passages, or falls back to the whole question."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon.benchmarks.biomystery import RULES, BioMysteryBench
from sheldon.core.types import Task, Usage
from sheldon.methods.sheldon import stages
from sheldon.methods.sheldon.schemas import PlanOut

DOMAINS = ["ncbi.nlm.nih.gov", "ensembl.org"]
QUESTION = "What disease do these samples have in common? Answer with one disease name."


def bench_task() -> tuple[BioMysteryBench, Task]:
    bench = BioMysteryBench(root=".", egress=True)
    question = bench._render({"id": "t", "question": QUESTION}, DOMAINS)
    return bench, Task(id="t", benchmark=bench.name, question=question,
                       payload={"allowed_domains": DOMAINS, "question": QUESTION})


def test_kept_passages_are_in_the_question():
    bench, task = bench_task()
    assert bench.kept_passages(task) == [QUESTION, RULES, bench.network_note(DOMAINS)]
    assert all(p in task.question for p in bench.kept_passages(task))


def plan_with(situation: str) -> SimpleNamespace:
    bench, task = bench_task()
    reply = SimpleNamespace(parsed=PlanOut(situation=situation, deliverable="Name the disease."), usage=Usage())

    async def complete(*_args, **_kwargs):
        return reply

    ctx = SimpleNamespace(llm=SimpleNamespace(complete=complete), budget=SimpleNamespace(charge=lambda _u: None),
                          trace=SimpleNamespace(log=lambda *_a, **_k: None), benchmark=bench)
    run = SimpleNamespace(ctx=ctx, task=task, plan=None, param=lambda _key, default=None: default)
    asyncio.run(stages.plan(run))
    return run


def test_plan_that_keeps_the_passages_is_accepted():
    _, task = bench_task()
    # Rewrapped lines still count as kept.
    assert plan_with(" ".join(task.question.split())).plan is not None


def test_plan_that_drops_the_network_note_is_rejected():
    bench, task = bench_task()
    assert plan_with(task.question.replace(bench.network_note(DOMAINS), "Network access is limited.")).plan is None


def test_plan_that_drops_the_rules_is_rejected():
    _, task = bench_task()
    assert plan_with(task.question.replace(RULES, "Follow the usual rules.")).plan is None


def test_plan_that_moves_the_question_to_the_deliverable_is_rejected():
    _, task = bench_task()
    assert plan_with(task.question.replace(f"## Question\n\n{QUESTION}", "")).plan is None


def test_plan_that_keeps_only_the_answer_form_of_the_question_is_rejected():
    _, task = bench_task()
    assert plan_with(task.question.replace(QUESTION, "Answer with one disease name.")).plan is None
