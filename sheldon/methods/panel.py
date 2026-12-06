"""`panel`: several independent analyses, each from a different angle, then one check that decides between them.

Each analysis call knows the question and works in its own folder of the shared workspace, without the other
analyses' reports. Each takes one angle (`frames`): the field's standard method, a contrast against a background
or control, or a check of identifiers and missing data first. Each ends with its leading answer, its strongest
rival and the computation that tells the two apart. The check call reads all reports, re-runs the computations
where they disagree with its own commands, and gives the answer the data support. When the data do not decide, it
keeps the answer that most analyses gave (the first analysis's answer when all differ). A call that returns no
text is followed by one short call that answers from what the earlier calls printed.
"""

from __future__ import annotations

from typing import Any

from sheldon.core.registry import methods
from sheldon.core.types import Prediction, RunContext, Task, Usage
from sheldon.methods.analyst import ANSWER_NOW
from sheldon.methods.base import Method, answer_format_hint, answer_from_text, ask, timer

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
and what it would print under each)."""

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


@methods.register("panel")
class Panel(Method):
    name = "panel"
    blurb = "independent analyses from different angles, then one check that decides"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        frames = list(self.param("frames", None) or FRAMES)
        analyse_steps = int(self.param("analyse_steps", 30))
        check_steps = int(self.param("check_steps", 30))
        hint = answer_format_hint(ctx)
        usage = Usage()
        reports: list[str] = []
        folders = [f"panel_{i + 1}" for i in range(len(frames))]
        with timer() as t:
            for i, frame in enumerate(frames):
                if not ctx.budget.ok():
                    break
                text, used = await ask(
                    ctx, ANALYSE.format(question=task.question, format_hint=hint, frame=frame, folder=folders[i],
                                        steps=analyse_steps),
                    system=ANALYSE_SYSTEM, tag=f"analyse_{i + 1}", max_tool_calls=analyse_steps)
                usage += used
                reports.append(text or "")
                ctx.trace.log("panel.report", analyst=i + 1, chars=len(text or ""), text=(text or "")[-6000:])
            shown = "\n\n".join(
                f"----- Analyst {i + 1} (folder {folders[i]}) -----\n"
                + (r or "(no report: the analyst ran out of tool calls; its files are in its folder)")
                for i, r in enumerate(reports))
            final = next((r for r in reports if r.strip()), "")
            if reports and ctx.budget.ok():
                checked, used = await ask(
                    ctx, CHECK.format(question=task.question, format_hint=hint, n=len(reports),
                                      folders=", ".join(folders[:len(reports)]), reports=shown, steps=check_steps),
                    system=CHECK_SYSTEM, tag="check", max_tool_calls=check_steps)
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
