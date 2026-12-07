"""`panel`: several independent analyses, each from a different angle, then one check that decides between them.

Each analysis call knows the question and works in its own folder of the shared workspace, without the other
analyses' reports. Each takes one angle (`frames`): the field's standard method, a contrast against a background
or control, or a check of identifiers and missing data first. Each ends with its leading answer, its strongest
rival and the computation that tells the two apart. The check call reads all reports, re-runs the computations
where they disagree with its own commands, and gives the answer the data support. When the data do not decide, it
keeps the answer that most analyses gave (the first analysis's answer when all differ). A call that returns no
text is followed by one short call that answers from what the earlier calls printed.

`contract` (default off): before the analyses, one call with no tools and no data writes how the question is to be
read (the unit of analysis, the comparison, numerator and denominator, pooled or per-unit values, filters, missing
values, how common each candidate cause is) with its primary and its most plausible other reading; every analysis
and the check follow it. `check_rivals` (default off): the check takes every leading answer and every strongest
rival as a candidate, sees the reports in an order drawn from the task id, derives the answer itself first, and
decides by computation under the reading; how many analyses named a candidate is not evidence, and when the
computations do not separate the candidates it takes the one the primary reading and the field's usual practice
favour.

`answer_rules` (default off) adds two rules to every analysis and the check: the question has an answer that the
data support, so the answer is never that it cannot be determined (when the direct route is missing, take the
indirect route the field uses and say how sure it is); and the answer is at the level of detail the question asks
for (when the data do not separate two finer categories, the more likely one of them, not their parent category).
`check_engine` / `check_engine_params` move the check call onto another engine or model, with `check_steps` tool
calls; the analyses stay on the run's engine. `reading_as_hypothesis` (default off, with `contract`) gives the reading
as a hypothesis: the analyses compute under both readings where they differ and keep the one the wording and the
data support, and the check's undecided case follows the wording and field practice, not the reading. `check_items`
(default off) makes the check decide each part of a many-part answer on its own and assemble the answer from the
best-supported value of each part.
"""

from __future__ import annotations

import copy
import dataclasses
import random
from typing import Any

from sheldon.core.registry import methods
from sheldon.core.types import Prediction, RunContext, Task, Usage
from sheldon.methods.analyst import ANSWER_NOW
from sheldon.methods.base import Method, answer_format_hint, answer_from_text, ask, timer
from sheldon.methods.stage import stage_engine

FRAMES = (
    "Use the standard method of the field for this kind of question, applied as directly as the data allow.",
    "Judge each candidate by how much it stands out against a background or a control in these data (a contrast, "
    "an enrichment, a specificity), not by its raw size: an item that is large everywhere is not evidence.",
    "Start from the identifiers and the data quality: count how many of the names or IDs you rely on are found in "
    "the data, treat an item that is not found as missing (not as zero), then answer with a different method or "
    "subset than the most obvious one.",
)

ANALYSE_SYSTEM = (
    "You are an expert data analyst. You answer a question about data files with commands in a shell. "
    "You keep working until the data, not your memory, supports the answer."
)

ANALYSE = """{question}

{format_hint}

Your angle on this question: {frame}

How to work (you have {steps} tool calls; keep the last few for your report):
1. Look at every file: its format, size, columns or records, and what each sample or row stands for.
2. Write your scripts and outputs in the folder {folder}/ of the workspace. Other analysts work in other folders;
   do not read them.
3. Run the analysis that your angle gives for the question as it is asked, and read the whole result, not only its
   top line.
4. Before you rely on a name or ID, check that the data contain it. A value you could not find is missing, not 0.
5. Check that your leading answer is the kind of thing the question asks for (its unit, its level of detail, one
   item or a list).

End with a report with these headings: Data, Analysis run (scripts and their paths), Results (the numbers),
Leading answer, Strongest rival, Deciding computation (the command that tells the leading answer from the rival,
and what it would print under each).{reading}"""

CONTRACT_SYSTEM = (
    "You are an expert in the analysis of biological data. You decide how a question is to be read before anyone "
    "looks at the data."
)

CONTRACT = """{question}

{format_hint}

Nobody has looked at the data yet, and you cannot see them. Do not guess the answer. Write how this question is to
be read, so that every analyst computes the same thing:
1. What exactly is asked: the kind of answer and its level of detail.
2. The unit of analysis (for example a patient, a sample, a read, a mutation, a gene).
3. The background, control or population that it is compared against, if any.
4. For a number or a share: the numerator, the denominator, and whether values are pooled over all units or
   computed per unit and then averaged.
5. The filters, and how a missing or not-found value counts (missing, not zero).
6. For a choice among causes or categories: weigh how common each is in a cohort like this one and how well it
   explains the whole pattern, not only one striking feature.
Then give: Primary reading, Most plausible other reading, and why the wording and the usual practice of the field
favour the primary reading. Keep it under 250 words."""

READING = """

How to read the question (written before anyone saw the data; follow it, and if the data make it impossible, say so
and say what you used instead):
{contract}"""

CHECK_SYSTEM = (
    "You are an expert reviewer of data analyses. You trust only what commands print. "
    "You decide between answers by running the computation that tells them apart."
)

CHECK = """{question}

{format_hint}

{n} analysts worked on this question independently, in the same workspace (folders {folders}). Their reports:

{reports}

Decide the answer with your own commands (you have {steps} tool calls; keep the last few for your answer):
1. Write down each analyst's leading answer. Answers that name the same thing in other words count as one.
2. Where they disagree, run the deciding computations they wrote, or a better one, and say what each printed.
   Check the points where analyses often go wrong: a name or ID not found and counted as zero, a raw ranking whose
   top is common everywhere, the wrong samples or the wrong comparison, an answer of the wrong kind.
3. Where they agree, re-check the main evidence once in a different way.
4. Give the final answer that the data support best. If your checks do not decide between the answers, give the
   answer that most analysts gave; if all differ, give the first analyst's answer. Say in two or three lines why."""

CHECK_RIVALS = """{question}

{format_hint}

{n} analysts worked on this question independently, in the same workspace (folders {folders}). Their reports, in
an order that says nothing about their quality:

{reports}
{reading}

Decide the answer with your own commands (you have {steps} tool calls; keep the last few for your answer):
1. List the candidates: every leading answer and every strongest rival, at most 6. Answers that name the same thing
   in other words count as one.
2. Derive the asked quantity yourself, from the data, under the reading above, without starting from any analyst's
   number or name.
3. For each candidate still in question, run the computation that tells it from the others (an analyst's deciding
   computation, or a better one) and say what it printed. Check the points where analyses often go wrong: a name or
   ID not found and counted as zero, a raw ranking whose top is common everywhere, the wrong samples or the wrong
   comparison, the wrong unit, denominator or way of pooling, an answer of the wrong kind.
4. Give the candidate, or your own derived answer, that the computations under the reading support. How many
   analysts named a candidate is not evidence. {undecided} Say in two or three lines why."""


ANSWER_RULES = """

Rules for the answer:
- The question has an answer that these data support. Never answer that it cannot be determined. If the direct
  route is missing (no label, no identifier, no metadata), take the indirect route that the field uses to infer it
  from the data, and give the best-supported answer with how sure you are.
- Answer at the level of detail the question asks for. If the data do not separate two finer categories, give the
  more likely of the two and say so; do not give the category that contains both."""


READING_HYPOTHESIS = """

A reading of the question, written before anyone saw the data. Treat it as a hypothesis, not a rule: compute the
quantity under the primary reading and, where it gives a different answer, under the other reading too; keep the
reading that the wording and the data support better, and say which and why:
{contract}"""

UNDECIDED_BINDING = """If the computations do not separate the candidates, give the one
   that the primary reading and the usual practice of the field favour, and say that the confidence is low."""

UNDECIDED_HYPOTHESIS = """If the computations do not separate the candidates, give the one
   that the wording of the question and the usual practice of the field favour, and say that the confidence is
   low; the reading written before the data does not decide against what the data show."""

CHECK_ITEMS = """

If the answer has several parts (a value for each of several items, samples or groups), decide each part on its
own: for each part, list the values the reports give it; where they differ, run the computation for that part; then
assemble the answer from the best-supported value of each part, which can come from different reports. Give every
part the question asks for."""


def with_engine(ctx: RunContext, engine: Any) -> RunContext:
    """A copy of the context whose calls run on `engine`; the tools and the workspace are the same."""
    if dataclasses.is_dataclass(ctx):
        return dataclasses.replace(ctx, engine=engine)
    moved = copy.copy(ctx)
    moved.engine = engine
    moved.get_engine = lambda: engine
    return moved


def without_tools(ctx: RunContext) -> RunContext:
    """A copy of the context with no probes, so the call can neither run a command nor read a file."""
    if dataclasses.is_dataclass(ctx):
        return dataclasses.replace(ctx, tools=None)
    bare = copy.copy(ctx)
    bare.tools = None
    return bare


@methods.register("panel")
class Panel(Method):
    name = "panel"
    blurb = "independent analyses from different angles, then one check that decides"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        frames = list(self.param("frames", None) or FRAMES)
        analyse_steps = int(self.param("analyse_steps", 30))
        check_steps = int(self.param("check_steps", 30))
        use_contract = bool(self.param("contract", False))
        check_rivals = bool(self.param("check_rivals", False))
        rules = ANSWER_RULES if self.param("answer_rules", False) else ""
        as_hypothesis = bool(self.param("reading_as_hypothesis", False))
        items = CHECK_ITEMS if self.param("check_items", False) else ""
        hint = answer_format_hint(ctx)
        usage = Usage()
        reports: list[str] = []
        folders = [f"panel_{i + 1}" for i in range(len(frames))]
        reading = ""
        with timer() as t:
            if use_contract and ctx.budget.ok():
                contract, used = await ask(
                    without_tools(ctx), CONTRACT.format(question=task.question, format_hint=hint),
                    system=CONTRACT_SYSTEM, tag="contract", max_tool_calls=1)
                usage += used
                ctx.trace.log("panel.contract", chars=len(contract or ""), text=(contract or "")[-4000:])
                if (contract or "").strip():
                    reading = (READING_HYPOTHESIS if as_hypothesis else READING).format(contract=contract.strip())
            for i, frame in enumerate(frames):
                if not ctx.budget.ok():
                    break
                text, used = await ask(
                    ctx, ANALYSE.format(question=task.question, format_hint=hint, frame=frame, folder=folders[i],
                                        steps=analyse_steps, reading=reading + rules),
                    system=ANALYSE_SYSTEM, tag=f"analyse_{i + 1}", max_tool_calls=analyse_steps)
                usage += used
                reports.append(text or "")
                ctx.trace.log("panel.report", analyst=i + 1, chars=len(text or ""), text=(text or "")[-6000:])
            order = list(range(len(reports)))
            if check_rivals:
                random.Random(task.id).shuffle(order)
            shown = "\n\n".join(
                f"----- Analyst {i + 1} (folder {folders[i]}) -----\n"
                + (reports[i] or "(no report: the analyst ran out of tool calls; its files are in its folder)")
                for i in order)
            final = next((r for r in reports if r.strip()), "")
            if reports and ctx.budget.ok():
                template = CHECK_RIVALS if check_rivals else CHECK
                fields = dict(question=task.question, format_hint=hint, n=len(reports),
                              folders=", ".join(folders[:len(reports)]), reports=shown, steps=check_steps)
                if check_rivals:
                    fields["reading"] = reading
                    fields["undecided"] = UNDECIDED_HYPOTHESIS if as_hypothesis else UNDECIDED_BINDING
                check_ctx = ctx
                if self.param("check_engine", None):
                    check_ctx = with_engine(ctx, stage_engine(ctx, self.param, "check"))
                checked, used = await ask(
                    check_ctx, template.format(**fields) + items + rules, system=CHECK_SYSTEM, tag="check",
                    max_tool_calls=check_steps)
                usage += used
                ctx.trace.log("panel.check", chars=len(checked or ""), text=(checked or "")[-6000:])
                final = checked or final
            if not final.strip() and ctx.budget.ok():
                final, used = await ask(
                    ctx, ANSWER_NOW.format(question=task.question, format_hint=hint, text=shown),
                    system=CHECK_SYSTEM, tag="answer_now", max_tool_calls=2)
                usage += used
            answer: Any = answer_from_text(ctx, task, final)
        return Prediction(task_id=task.id, answer=answer, attempts=[answer], rounds=len(reports) + 1, usage=usage,
                          wall_s=t.elapsed, extra={"raw": final[-2000:]})
