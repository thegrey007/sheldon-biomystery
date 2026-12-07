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


ENGINE_TEXT = ("# Environment\nYou have been invoked in the following environment:\n - Primary working directory: "
               "/work/sheldon/.cache/claude-cli\n - Platform: linux\n - Shell: bash\nYou are powered by the model "
               "named Haiku.")


def plan_with(situation: str, **params) -> SimpleNamespace:
    """The plan step under `plan_keeps_question` (on unless a test sets it)."""
    params = {"plan_keeps_question": True, **params}
    bench, task = bench_task()
    reply = SimpleNamespace(parsed=PlanOut(situation=situation, deliverable="Name the disease."), usage=Usage())

    async def complete(*_args, **_kwargs):
        return reply

    ctx = SimpleNamespace(llm=SimpleNamespace(complete=complete), budget=SimpleNamespace(charge=lambda _u: None),
                          trace=SimpleNamespace(log=lambda *_a, **_k: None), benchmark=bench)
    run = SimpleNamespace(ctx=ctx, task=task, plan=None, param=lambda key, default=None: params.get(key, default))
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


def test_foreign_words_count_only_text_that_is_not_in_the_source():
    source = "The samples were taken from three patients. Name the shared disease in one word."
    assert stages.foreign_words("the samples were taken from three patients.", source) == 0
    assert stages.foreign_words("The   samples were TAKEN from three\npatients", source) == 0
    assert stages.foreign_words("Platform linux shell bash. The samples were taken from three patients.", source) == 4
    assert stages.foreign_words("one two three", source) == 3


def test_plan_that_copies_engine_text_is_rejected_only_under_the_limit():
    _, task = bench_task()
    leaked = ENGINE_TEXT + "\n\n" + task.question
    assert stages.foreign_words(leaked, task.question) > 5
    assert plan_with(leaked).plan is not None
    assert plan_with(leaked, plan_foreign_word_limit=5).plan is None
    assert plan_with(task.question, plan_foreign_word_limit=5).plan is not None
    assert "expert" in task.question
    edited = task.question.replace("expert", "skilled", 1)
    # The edit is the 4th word, so the 3 words before it are in no run of 6 that the statement holds.
    assert stages.foreign_words(edited, task.question) == 4
    assert plan_with(edited, plan_foreign_word_limit=5).plan is not None


def test_without_the_switch_a_plan_that_drops_a_passage_still_stands():
    bench, task = bench_task()
    dropped = task.question.replace(bench.network_note(DOMAINS), "Network access is limited.")
    assert plan_with(dropped, plan_keeps_question=False).plan is not None
