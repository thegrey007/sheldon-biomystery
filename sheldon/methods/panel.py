"""`panel`: independent analysts with different perspectives, then an adjudicator.

    analyse   `n_analysts` solvers, each in its own context, each with the
              analysis protocol and one perspective (`PERSPECTIVES`); they do
              not see each other's work
    adjudicate  one agent with the same tools gets the task and every
              analyst's report. Where the analysts agree, it checks the shared
              result for a shared mistake; where they disagree, it finds the
              point of disagreement and runs the computation that settles it.
              Its answer is the method's answer.

A single solver anchors on its first reading, and a reviewer that starts from
that answer can anchor on it too. Independent analysts with different starting
points make the rival answers explicit before any of them is believed, and the
adjudicator decides between them with data, not by vote.

    method: panel
    params:
      n_analysts: 3
"""

from __future__ import annotations

import asyncio

from sheldon.core.registry import methods
from sheldon.core.types import Prediction, RunContext, Task, Usage
from sheldon.methods.base import Method, answer_format_hint, answer_from_text, ask, timer
from sheldon.methods.direct import SYSTEM
from sheldon.methods.protocol import protocol

PERSPECTIVES = (
    "Your perspective: a careful standard analysis. Do the analysis that an expert in this data type "
    "would do first, and do it thoroughly.",
    "Your perspective: the skeptic. Before any analysis, write down how the most obvious reading of "
    "the data and of the question could be wrong. Test those ways first, and only then build the answer.",
    "Your perspective: predict before you look. From the biology of the system and from the facts in "
    "the question (the treatments, the organism, the tissue, the platform), write down what the data "
    "should show under each candidate answer. Then test those predictions, and prefer predictions "
    "that differ between candidates.",
)

ADJUDICATE = """\
Several analysts worked on the problem below independently, each from a different perspective. Their \
reports follow. They may all be wrong, and the majority is not evidence.

Your job is to give the answer that the data support.
- Where the analysts disagree, find the exact point where their reasoning diverges, and run the \
computation that settles it. Recompute from the raw data; do not trust their numbers or the files \
they left in the work folder.
- Where they agree, check whether they share a mistake: an assumption none of them tested, a fact in \
the question that none of them used, a part of the data none of them looked at, or a statistic that \
favours one answer by construction.
- Check the final answer against every fact that the question states.
{adjudicate_checks}
End with an audit (the facts from the question and whether the answer satisfies each, the rival \
answer and the result that rejects it, how much of the data the answer rests on), then the final answer.

# The problem

{question}

# The analysts' reports

{reports}
"""

#: Added with `evidence_checks: true`, as `review.REVIEW_CHECKS`.
ADJUDICATE_CHECKS = """- Calibrate every test that decides between the answers: show what it gives on permuted or swapped labels, or on a simulated case where the answer is known. A test that favours one answer whatever the truth is decides nothing.
- Use what is known about the system: predict the direction of the effects under each answer from the treatments, organism and tissue in the question, and check the prediction.
"""

#: The tail of each report that the adjudicator sees; the audit and answer are at its end.
REPORT_CHARS = 8000


def _tail(text: str) -> str:
    return text if len(text) <= REPORT_CHARS else "[... earlier part cut ...]\n" + text[-REPORT_CHARS:]


@methods.register("panel")
class Panel(Method):
    name = "panel"
    blurb = "independent analysts with different perspectives, then an adjudicator who tests their disagreements"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        n = max(1, min(int(self.param("n_analysts", 3)), len(PERSPECTIVES)))
        protocol_text = protocol(bool(self.param("evidence_checks", False)))
        usage = Usage()
        with timer() as t:
            async def analyse(i: int) -> tuple[str, Usage]:
                folder = (f"Other analysts work at the same time in the same work folder. Write your own "
                          f"files only under `$SHELDON_WORKSPACE/analyst{i + 1}/`.")
                prompt = (f"{task.question}\n\n{PERSPECTIVES[i]}\n\n{folder}\n\n{protocol_text}\n"
                          f"{answer_format_hint(ctx)}")
                return await ask(ctx, prompt, system=SYSTEM, tag=f"analyst{i + 1}")

            results = await asyncio.gather(*(analyse(i) for i in range(n)))
            reports = []
            for i, (text, u) in enumerate(results):
                usage += u
                reports.append(text)
                ctx.trace.log("panel.analyst", index=i + 1, chars=len(text))
            joined = "\n\n".join(f"## Analyst {i + 1}\n\n{_tail(r) or '(no report)'}" for i, r in enumerate(reports))
            final = ""
            if ctx.budget.ok():
                final, u = await ask(ctx, ADJUDICATE.format(question=task.question, reports=joined,
                                                       adjudicate_checks=ADJUDICATE_CHECKS if
                                                       self.param("evidence_checks", False) else "")
                                     + f"\n\n{answer_format_hint(ctx)}", system=SYSTEM, tag="adjudicate")
                usage += u
            if not final.strip():
                final = next((r for r in reports if r.strip()), "")
                ctx.trace.log("panel.no_adjudication")
            answer = answer_from_text(ctx, task, final)
        return Prediction(
            task_id=task.id,
            answer=answer,
            attempts=[answer],
            rounds=n,
            usage=usage,
            wall_s=t.elapsed,
            extra={"analysts": [r[-1500:] for r in reports], "raw": final[-2000:]},
        )
