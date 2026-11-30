"""`review`: one solver, then rounds of an independent adversarial reviewer.

    solve     the task, with `ANALYSIS_PROTOCOL` appended: state the question's
              facts and the assumptions, use all the data, test the strongest
              rival answer, end with an audit
    review    a new agent, in a new context with the same tools, gets the task,
              the answer and the solver's report, and tries to break the
              answer: it recomputes the results the answer rests on from the
              raw data, tests the strongest rival, and checks each stated fact.
              It ends with `VERDICT: HOLDS`, `BROKEN` or `UNCERTAIN`.
    revise    the solver, in a new context, gets its report and the review and
              must answer each point with a computation; it may keep or change
              the answer, but a change needs data that support it

`review` and `revise` repeat until a review says HOLDS or `review_rounds` is
spent. The answer is the last solver answer: the reviewer never answers, so a
reviewer that is wrong cannot replace the answer by assertion alone.

Each step is one `ask`, so it runs on whatever engine the config names. The
work folder persists between steps; the reviewer is told not to trust what the
solver left there.

    method: review
    params:
      review_rounds: 2
      gap_rounds: 0         # rounds that send the report's own open items back
      evidence_checks: false
      verify_closure: false # a checker grades each item after a close step;
                            # the items not closed with the named check go back
      strict_verdict: false # HOLDS counts only with a `RULE n: DONE` line per rule
      gap_checklist: false  # the gap call also looks for unlisted members, unchecked
                            # filters, tools not run, weak results and unchecked labels
      specific_answer: false # close and revise steps keep the detail the question asks for
"""

from __future__ import annotations

import re

from pydantic import BaseModel

from sheldon.core.registry import methods
from sheldon.core.types import Prediction, RunContext, Task, Usage
from sheldon.methods.base import Method, answer_format_hint, answer_from_text, ask, timer
from sheldon.methods.direct import SYSTEM
from sheldon.methods.protocol import protocol

REVIEW = """\
You are an independent reviewer. Another analyst answered the problem below. Your job is to find \
out whether the answer is wrong. Assume that it may be wrong in a way the analyst did not see.

Rules for the review:
- Do not trust the analyst's numbers, files or reasoning. Recompute from the raw data, with your own \
commands, every result that the answer rests on. Files the analyst left in the work folder may be wrong.
- List each assumption that the answer depends on, and test it with a command.
- Check the answer against every fact that the question states.
- Construct the strongest alternative answer, and run a test whose result differs between it and the \
given answer. A test that both answers pass decides nothing.
- Check whether the analysis used all the relevant data, and whether its statistic favours one answer \
by construction.
- Look for errors in the logic: a step that does not follow, a label read the wrong way, a group \
mixed up, a direction reversed.
{review_checks}
Report each defect with the command and output that shows it. Do not report style, and do not ask for \
work that would not change the answer.

End with exactly one line:
VERDICT: HOLDS (no defect that could change the answer), BROKEN (the data contradict the answer), \
or UNCERTAIN (a test that could change the answer was not decisive)
If BROKEN or UNCERTAIN, say before that line which answer the data support and why.

# The problem

{question}

# The analyst's report and answer

{report}
"""

REVISE = """\
You answered the problem below. An independent reviewer then checked your answer. Your report and the \
review follow.

Go through each point of the review. For each one, check it against the data with a command; do not \
argue from memory. If the reviewer is right, fix the analysis. If the reviewer is wrong, show the \
computation that shows it. Change your answer only if the data support the change, and keep it only if \
it survives the checks. Then write the audit again and give the final answer.

# The problem

{question}

# Your earlier report and answer

{report}

# The review

{review}
"""

#: Added to the review rules with `evidence_checks: true`: the reviewer's own
#: deciding test can be biased in the same way as the analyst's.
REVIEW_CHECKS = """- Calibrate every test that you use to decide, yours and the analyst's: show what it gives on permuted or swapped labels, or on a simulated case where the answer is known. A test that favours one answer whatever the truth is decides nothing.
- Use what is known about the system: predict the direction of the effects under each candidate from the treatments, organism and tissue in the question, and check the prediction.
"""

_VERDICT = re.compile(r"VERDICT:\s*\**\s*(HOLDS|BROKEN|UNCERTAIN)", re.IGNORECASE)
GAPS = """Below is an analyst's report on a data analysis problem. List every item in it that is still open and could change the answer: a check, test or analysis that the analyst says was not done or not run; an assumption marked as inferred, likely or unverified; a caveat or weakness the analyst names; a fact in the question that the report does not use.{checklist} Quote or closely paraphrase each item, one per entry, at most {max_items}. Do not add items of your own and do not list items the report says were done. Return an empty list if nothing is open.

# The question

{question}

# The report

{report}
"""

#: Added to `GAPS` with `gap_checklist: true`: kinds of open item that the
#: report shows without naming them as open.
GAPS_CHECKLIST = """ Also list each of these that the report shows: a count or set given as the answer without its members listed and checked; a filter, threshold or exclusion whose removed items were not looked at; a tool or package installed or named but not run; a weak result (adjusted p above 0.05, a small fold change, a margin inside the noise) used to decide; groups or labels from the question used without a check that the data agree with them; a constraint of the question that the answer was not checked against; two methods or aggregations that give different answers, decided without running the standard method of the field."""

CLOSE = """You answered the problem below. Your report leaves items open that could change the answer: checks you did not run, assumptions you did not verify, caveats you named. They are listed below. Do each one now, with commands on the data. For each item give the command, the result, and whether it changes the answer. If an item cannot be done with the data and tools you have, say exactly why. Then write the audit again and give the final answer; change the answer if the results require it.

# The problem

{question}

# Your earlier report and answer

{report}

# Open items

{items}
"""


#: Added to `CLOSE` with `verify_closure: true`: a weaker check put in place of
#: the named one leaves the item open.
CLOSE_STRICT = """Run the check that each item names. A different, weaker check does not close an item: if the named check cannot be run, say exactly why, and run the strongest check that can. Do not mark an item done because a related result looks reassuring."""

#: Added to `CLOSE` and `REVISE` with `specific_answer: true`: doubt must not
#: turn an answer into a less specific one than the question asks for.
SPECIFIC_ANSWER = """Give the answer at the level of detail that the question asks for. If the data cannot decide between specific options, name the most probable one, using the context of the question and what is known about this kind of data (for example which option is the usual one in such a dataset), and state the doubt in the report. Do not replace a specific answer with a general category, a range or "cannot be determined"."""

CHECK_CLOSURE = """An analyst was given a list of open items and asked to close each one with a command on the data. Below are the items and the analyst's new report. For each item, in order, decide: "closed" if the report shows the check that the item names was run and gives its result; "weaker" if a different or weaker check was run in its place (for example a ranking in place of a calibrated test, or a related number in place of the named comparison); "not_done" if the report does not address it. Judge only from what the report shows. Give a one-sentence reason for each item.

# The question

{question}

# The open items

{items}

# The analyst's new report

{report}
"""

#: Added to `REVIEW` with `strict_verdict: true`.
RULE_LEDGER = """Before the verdict line, write one line per review rule above, in the order given: `RULE n: DONE` and the command whose output applied it, or `RULE n: SKIPPED` and the reason. There are {n_rules} rules. A HOLDS verdict with a skipped or missing rule counts as UNCERTAIN.
"""


class OpenItems(BaseModel):
    """The open items that `GAPS` extracts from a report."""

    items: list[str]


class ItemStatus(BaseModel):
    item: str
    status: str
    reason: str


class ClosureCheck(BaseModel):
    """The status of each open item after a close step, from `CHECK_CLOSURE`."""

    items: list[ItemStatus]


#: The tail of a report that a later prompt quotes; the audit and answer are at its end.
REPORT_CHARS = 12000


def review_verdict(text: str) -> str:
    """The last `VERDICT:` in a review, upper case, or "MISSING"."""
    found = _VERDICT.findall(text or "")
    return found[-1].upper() if found else "MISSING"


#: The bullets of `REVIEW`, without and with `REVIEW_CHECKS`.
REVIEW_RULES = 6
_RULE = re.compile(r"^\W*RULE\s*(\d+)\s*:\s*\**\s*(DONE|SKIPPED)", re.IGNORECASE | re.MULTILINE)


def ledger_verdict(text: str, n_rules: int) -> str:
    """`review_verdict`, with HOLDS turned to UNCERTAIN unless every rule is `RULE n: DONE`."""
    verdict = review_verdict(text)
    if verdict != "HOLDS":
        return verdict
    done = {int(n) for n, status in _RULE.findall(text or "") if status.upper() == "DONE"}
    skipped = {int(n) for n, status in _RULE.findall(text or "") if status.upper() == "SKIPPED"}
    if skipped or not set(range(1, n_rules + 1)) <= done:
        return "UNCERTAIN"
    return verdict


def solve_prompt(task: Task, ctx: RunContext, evidence_checks: bool = False) -> str:
    return f"{task.question}\n\n{protocol(evidence_checks)}\n{answer_format_hint(ctx)}"


def _tail(text: str) -> str:
    return text if len(text) <= REPORT_CHARS else "[... earlier part cut ...]\n" + text[-REPORT_CHARS:]


async def open_items(ctx: RunContext, task: Task, report: str, max_items: int = 8,
                     checklist: bool = False) -> tuple[list[str], Usage]:
    """The items a report leaves open, from one plain call with no tools."""
    res = await ctx.llm.complete(GAPS.format(question=task.question, report=_tail(report), max_items=max_items,
                                             checklist=GAPS_CHECKLIST if checklist else ""),
                                 schema=OpenItems, tag="gaps")
    ctx.budget.charge(res.usage)
    items = list(res.parsed.items) if res.parsed is not None else []
    return [i.strip() for i in items if i.strip()][:max_items], res.usage


async def unclosed_items(ctx: RunContext, task: Task, items: list[str], report: str) -> tuple[list[str], Usage]:
    """The items that a close step left open or closed with a weaker check, each with the reason."""
    listed = "\n".join(f"{k + 1}. {item}" for k, item in enumerate(items))
    res = await ctx.llm.complete(CHECK_CLOSURE.format(question=task.question, items=listed, report=_tail(report)),
                                 schema=ClosureCheck, tag="closure")
    ctx.budget.charge(res.usage)
    if res.parsed is None:
        return list(items), res.usage
    return [f"{s.item} (still open: {s.reason})" for s in res.parsed.items
            if s.status.strip().lower() != "closed"], res.usage


@methods.register("review")
class Review(Method):
    name = "review"
    blurb = "solver with an analysis protocol, then rounds of an independent adversarial reviewer"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        rounds = int(self.param("review_rounds", 2))
        gap_rounds = int(self.param("gap_rounds", 0))
        evidence_checks = bool(self.param("evidence_checks", False))
        verify_closure = bool(self.param("verify_closure", False))
        strict_verdict = bool(self.param("strict_verdict", False))
        gap_checklist = bool(self.param("gap_checklist", False))
        max_items = 10 if gap_checklist else 8
        specific = f"\n\n{SPECIFIC_ANSWER}" if self.param("specific_answer", False) else ""
        n_rules = REVIEW_RULES + (2 if evidence_checks else 0)
        review_checks = (REVIEW_CHECKS if evidence_checks else "") + (
            RULE_LEDGER.format(n_rules=n_rules) if strict_verdict else "")
        close_rules = f"\n\n{CLOSE_STRICT}" if verify_closure else ""
        usage = Usage()
        history: list[dict] = []
        gaps: list[dict] = []

        async def close_gaps(report: str, stage: str) -> tuple[str, Usage]:
            """Send the report's own open items back until none remain or `gap_rounds` is spent.

            With `verify_closure`, the items of a later round are the ones the last
            close step did not close with the named check; fresh items are extracted
            only when all of those are closed."""
            spent = Usage()
            pending: list[str] = []
            for g in range(gap_rounds):
                if not ctx.budget.ok():
                    break
                if pending:
                    items = pending
                else:
                    items, u = await open_items(ctx, task, report, max_items, gap_checklist)
                    spent += u
                ctx.trace.log("review.gaps", stage=stage, round=g + 1, n_items=len(items), carried=bool(pending))
                gaps.append({"stage": stage, "round": g + 1, "items": items})
                if not items or not ctx.budget.ok():
                    break
                listed = "\n".join(f"{k + 1}. {item}" for k, item in enumerate(items))
                closed, u = await ask(ctx, CLOSE.format(question=task.question, report=_tail(report), items=listed)
                                      + close_rules + specific + f"\n\n{answer_format_hint(ctx)}",
                                      system=SYSTEM, tag=f"close-{stage}{g + 1}")
                spent += u
                if closed.strip():
                    report = closed
                pending = []
                if verify_closure and closed.strip() and ctx.budget.ok():
                    pending, u = await unclosed_items(ctx, task, items, closed)
                    spent += u
                    ctx.trace.log("review.closure", stage=stage, round=g + 1, n_open=len(pending))
                    gaps[-1]["still_open"] = pending
            return report, spent

        with timer() as t:
            report, u = await ask(ctx, solve_prompt(task, ctx, evidence_checks), system=SYSTEM, tag="solve")
            usage += u
            report, u = await close_gaps(report, "solve")
            usage += u
            answers = [answer_from_text(ctx, task, report)]
            for i in range(rounds):
                if not ctx.budget.ok():
                    ctx.trace.log("budget.stop", where="review", reason=ctx.budget.reason())
                    break
                review, u = await ask(ctx, REVIEW.format(question=task.question, report=_tail(report),
                                                    review_checks=review_checks),
                                      system=SYSTEM, tag=f"review{i + 1}")
                usage += u
                verdict = ledger_verdict(review, n_rules) if strict_verdict else review_verdict(review)
                ctx.trace.log("review.verdict", round=i + 1, verdict=verdict, chars=len(review))
                history.append({"round": i + 1, "verdict": verdict, "review": review[-3000:]})
                if verdict == "HOLDS":
                    break
                if not ctx.budget.ok():
                    break
                revised, u = await ask(
                    ctx,
                    REVISE.format(question=task.question, report=_tail(report), review=_tail(review))
                    + specific + f"\n\n{answer_format_hint(ctx)}",
                    system=SYSTEM, tag=f"revise{i + 1}")
                usage += u
                if revised.strip():
                    report, u = await close_gaps(revised, f"revise{i + 1}")
                    usage += u
                    answers.append(answer_from_text(ctx, task, report))
                    ctx.trace.log("review.revised", round=i + 1, chars=len(revised))
        return Prediction(
            task_id=task.id,
            answer=answers[-1],
            attempts=[answers[-1]],
            rounds=len(history),
            usage=usage,
            wall_s=t.elapsed,
            extra={"answers": [str(a)[-1500:] for a in answers], "reviews": history, "gaps": gaps,
                   "raw": report[-2000:]},
        )
