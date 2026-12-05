"""`analyst`: one connected analysis by an agent that knows the question, then one review of it.

Call 1 (analyse) inspects the data, runs the analysis the question asks for, and ends with a report that
lists the rival answers and the data evidence for and against each. Call 2 (review) reads that report,
re-checks the leading answer's main evidence with its own commands, runs what tells the leading rivals
apart, and gives the final answer. Both calls use the same shell and workspace, so files that call 1
saved are there for call 2. A call that returns no text is followed by one short call that answers
from what the earlier calls printed.
"""

from __future__ import annotations

from typing import Any

from sheldon.core.registry import methods
from sheldon.core.types import Prediction, RunContext, Task, Usage
from sheldon.methods.base import Method, answer_format_hint, answer_from_text, ask, timer

ANALYSE_SYSTEM = (
    "You are an expert data analyst. You answer a question about data files with commands in a shell. "
    "You keep working until the data, not your memory, supports the answer."
)

ANALYSE = """{question}

{format_hint}

How to work (you have {steps} tool calls; keep the last few for your report):
1. Look at every file: its format, size, columns or records, and what each sample or row stands for.
2. Decide which analysis answers the question as it is asked. Where the field has a standard method for that
   kind of question, use it. Write the analysis as a script in the workspace so that it can be run again.
3. Run it and read what it prints. Look at the whole result, not only its top line: the top of a ranking is
   often a common or background item, and a pattern across many items can matter more than one item.
4. From the results, list the 3 to 5 answers that the data leave most plausible. Include an answer that the
   data point to even when it is not the textbook answer for this kind of data. For each answer, say which
   printed numbers support it and which go against it.
5. Check that your leading answer is the kind of thing the question asks for (its unit, its level of detail,
   one item or a list).

End with a report with these headings: Data, Analysis run (scripts and their paths), Results (the numbers),
Rival answers (each with evidence for and against), Leading answer."""

REVIEW_SYSTEM = (
    "You are an expert reviewer of a data analysis. You trust only what commands print. "
    "You change the answer when the data support another answer better."
)

REVIEW = """{question}

{format_hint}

An analyst worked on this question in the same workspace. Their report:

-----
{report}
-----

Review it with your own commands (you have {steps} tool calls; keep the last few for your answer):
1. Re-run or re-compute the main evidence for the leading answer in a different way (another method, another
   threshold, another subset). Say whether it holds.
2. For the two or three strongest rival answers, run the analysis that would tell them apart, and say what it
   printed.
3. Ask whether the analysis matches the question: the right samples, the right comparison, the right kind of
   answer. If the report missed an answer that the data point to, test it.
4. Give the final answer that the data support best, and say in two or three lines why it beats the rivals."""

ANSWER_NOW = """{question}

{format_hint}

Earlier work on this question printed the text below. Answer now from it, with no more analysis.

-----
{text}
-----"""


@methods.register("analyst")
class Analyst(Method):
    name = "analyst"
    blurb = "one connected analysis, then one review (two calls)"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        analyse_steps = int(self.param("analyse_steps", 40))
        review_steps = int(self.param("review_steps", 30))
        hint = answer_format_hint(ctx)
        usage = Usage()
        with timer() as t:
            report, used = await ask(
                ctx, ANALYSE.format(question=task.question, format_hint=hint, steps=analyse_steps),
                system=ANALYSE_SYSTEM, tag="analyse", max_tool_calls=analyse_steps)
            usage += used
            ctx.trace.log("analyst.report", chars=len(report or ""), text=(report or "")[-6000:])
            final = report or ""
            if ctx.budget.ok():
                review, used = await ask(
                    ctx, REVIEW.format(question=task.question, format_hint=hint, steps=review_steps,
                                       report=report or "(the analyst ran out of tool calls before the report; "
                                                        "the files they saved are in the workspace)"),
                    system=REVIEW_SYSTEM, tag="review", max_tool_calls=review_steps)
                usage += used
                ctx.trace.log("analyst.review", chars=len(review or ""), text=(review or "")[-6000:])
                final = review or final
            if not final.strip() and ctx.budget.ok():
                final, used = await ask(
                    ctx, ANSWER_NOW.format(question=task.question, format_hint=hint, text=report or ""),
                    system=REVIEW_SYSTEM, tag="answer_now", max_tool_calls=2)
                usage += used
            answer: Any = answer_from_text(ctx, task, final)
        return Prediction(task_id=task.id, answer=answer, attempts=[answer], rounds=2, usage=usage,
                          wall_s=t.elapsed, extra={"raw": final[-2000:]})
