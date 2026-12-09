"""`analyses_seed`: independent analyses before round 1, whose candidate answers are round 1's first hypotheses.

The analyses follow the `multi_angle` method of the sheldon-contender repository: each analysis knows the
question, works in its own folder `angle_N` of the shared workspace without the other reports, takes one angle
(`ANGLES`) and ends with its leading answer, its strongest rival and the computation that tells the two apart.
In place of that method's check call, one call with no tools collects the distinct leading answers and rivals
(`analyses_seed_max`, 4) and code files them as pending round-1 hypotheses, so the loop tests them. Round 1's
explore sees them as already held and proposes other kinds of answer.

`analyses_readings` (default off): before the analyses, one call with no tools and no data lists the readings
of the question that can give different answers, without choosing one; each analysis computes the answer under
each reading where they differ. `analyses_kinds_first` (0 = none): the analysis with this number lists at least
four candidate answers of different kinds and checks each against the data before it chooses its lead.
`analyses_answer_rules` (default off): never answer that it cannot be determined, and answer at the level of
detail asked. A pool call that returns no candidate leaves the leads and rivals that code reads from the
reports' headings.

`check_before_finalize` (default off): after the last round, one call with tools sees every hypothesis (shelved ones
too, best first) and the analyses' reports, runs the computations that tell the candidates apart and writes a report.
It changes no hypothesis; finalize reads the report beside the hypotheses and the observations.
"""

from __future__ import annotations

import re

from sheldon.core.types import Usage
from sheldon.methods.base import answer_format_hint, ask
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.run import Run, Step, staged
from sheldon.methods.sheldon.schemas import (
    SUBMIT_CANDIDATES,
    SUBMIT_READINGS,
    AnalysesPoolOut,
    ReadingsOut,
)
from sheldon.methods.stage import isolated

ANGLES = (
    "Use the standard method of the field for this kind of question, applied as directly as the data allow.",
    "Judge each candidate that you find in the data by how much it stands out against a background or a control in "
    "these data (a contrast, an enrichment, a specificity), not by its raw size: an item that is large everywhere is "
    "not evidence.",
    "Start from the identifiers and the data quality: count how many of the names or IDs you rely on are found in "
    "the data, treat an item that is not found as missing (not as zero), then answer with a different method or "
    "subset than the most obvious one.",
)

#: The most readings that `analyses_readings` lists.
MAX_READINGS = 4

#: The most characters of one report that the pool call and the trace keep (its end, where the answer is).
REPORT_CHARS = 6000

_LEAD_HEAD = re.compile(r"(?im)^[#*\s\-]*leading answer\b")
_RIVAL_HEAD = re.compile(r"(?im)^[#*\s\-]*strongest rival\b")
_NEXT_HEAD = re.compile(r"(?im)^[#*\s\-]*(leading answer|strongest rival|deciding computation|caveat)\b")
_FILLER = re.compile(r"^[\s:.*#\-()]*")


def section_line(report: str, head: re.Pattern[str]) -> str:
    """The first line under the last heading that matches `head` and has text before the next heading
    (at most 300 characters), or ""."""
    text = report or ""
    for start in reversed([m.end() for m in head.finditer(text)]):
        rest = _FILLER.sub("", text[start:], count=1)
        stop = _NEXT_HEAD.search(rest)
        if stop:
            rest = rest[:stop.start()]
        line = next((x.strip(" *-") for x in rest.split("\n") if x.strip(" *:-")), "")
        if line:
            return line[:300].strip("* ")
    return ""


def heading_candidates(reports: list[str]) -> list[str]:
    """The leading answers, then the strongest rivals, read from the report headings, without exact repeats."""
    leads = [section_line(r, _LEAD_HEAD) for r in reports]
    rivals = [section_line(r, _RIVAL_HEAD) for r in reports]
    return list(dict.fromkeys(x for x in leads + rivals if x))


def readings_step(run: Run) -> Step:
    ctx = dict(question=run.task.question, answer_hint=answer_format_hint(run.ctx), max_readings=MAX_READINGS)
    return Step("analyses_readings", ctx, ReadingsOut, SUBMIT_READINGS, "analyses_readings", steps=1,
                allow_search=False)


def pool_step(run: Run, reports: list[str], max_candidates: int) -> Step:
    shown = "\n\n".join(f"----- Analysis {i + 1} (folder angle_{i + 1}) -----\n"
                        + (r[-REPORT_CHARS:] if r.strip() else "(no report: the analysis ran out of tool calls)")
                        for i, r in enumerate(reports))
    ctx = dict(question=run.task.question, reports=shown, max_candidates=max_candidates)
    return Step("analyses_pool", ctx, AnalysesPoolOut, SUBMIT_CANDIDATES, "analyses_pool", steps=1,
                allow_search=False)


async def seed(run: Run) -> Usage:
    """Run the readings call (with `analyses_readings`), the analyses and the pool call, and file the candidates as
    pending round-1 hypotheses. Returns the usage."""
    ctx, usage = run.ctx, Usage()
    angles = list(run.param("analyses_angles", None) or ANGLES)
    steps = int(run.param("analyses_steps", 30))
    max_candidates = int(run.param("analyses_seed_max", 4))
    kinds_first = int(run.param("analyses_kinds_first", 0))
    readings: list[str] = []
    if run.param("analyses_readings", False) and ctx.budget.ok():
        asked = await staged(run, readings_step(run))
        usage += asked.usage
        readings = [r.strip() for r in (asked.parsed.readings if asked.parsed else []) if r.strip()][:MAX_READINGS]
        ctx.trace.log("analyses.readings", readings=readings)
    reports: list[str] = []
    for i, angle in enumerate(angles):
        if not ctx.budget.ok():
            break
        prompt = render("analyses_report", question=run.task.question, answer_hint=answer_format_hint(ctx),
                        frame=angle, folder=f"angle_{i + 1}", steps=steps, kinds_first=kinds_first == i + 1,
                        readings=readings, answer_rules=bool(run.param("analyses_answer_rules", False)))
        text, used = await ask(isolated(ctx), prompt.user, system=prompt.system, tag=f"analyses_{i + 1}",
                               max_tool_calls=steps)
        usage += used
        reports.append(text or "")
        ctx.trace.log("analyses.report", analysis=i + 1, chars=len(text or ""), text=(text or "")[-REPORT_CHARS:])
    drafts: list[tuple[str, str]] = []
    if any(r.strip() for r in reports) and ctx.budget.ok():
        asked = await staged(run, pool_step(run, reports, max_candidates))
        usage += asked.usage
        drafts = [(d.statement, d.rationale) for d in (asked.parsed.candidates if asked.parsed else [])
                  if d.statement.strip()]
    source = "pool"
    if not drafts:
        source = "headings"
        drafts = [(line, "a leading answer or strongest rival of an independent analysis")
                  for line in heading_candidates(reports)]
    filed = [h.id for h in (run.state.add(statement, rationale, "", 1) for statement, rationale in
                            drafts[:max_candidates]) if h]
    run.analyses_seeded = filed
    run.analyses_reports = reports
    ctx.trace.log("analyses.seeded", source=source, hypotheses=filed, offered=len(drafts),
                  statements=[s[:300] for s, _ in drafts[:max_candidates]])
    return usage


def seeded_statements(run: Run) -> list[str]:
    """The statements of the hypotheses that the analyses filed, for round 1's explore."""
    return [run.state.hypotheses[i].statement for i in run.analyses_seeded if i in run.state.hypotheses]


def check_prompt(run: Run, steps: int):
    """The prompt of the check before finalize: every tested hypothesis best first, then the untested ones, and
    the analyses' reports."""
    s = run.state
    reports = run.analyses_reports
    ranked = s.ranked()
    every = ranked + [h for h in s.hypotheses.values() if h not in ranked]
    shown = "\n\n".join(f"----- Analysis {i + 1} (folder angle_{i + 1}) -----\n"
                        + (r[-REPORT_CHARS:] if r.strip() else "(no report)") for i, r in enumerate(reports))
    return render("check_before_finalize", question=run.task.question, answer_hint=answer_format_hint(run.ctx),
                  hypotheses="\n".join(s.render_hypothesis(h) for h in every) or "(none)",
                  reports=shown if any(r.strip() for r in reports) else "",
                  folders=", ".join(f"angle_{i + 1}" for i in range(len(reports))), steps=steps)


async def check(run: Run) -> Usage:
    """`check_before_finalize`: one call with tools that compares the candidates; its report is kept in
    `run.check_report` for finalize. No hypothesis changes. Returns the usage."""
    if not run.ctx.budget.ok():
        return Usage()
    steps = int(run.param("check_steps", 30))
    prompt = check_prompt(run, steps)
    text, used = await ask(isolated(run.ctx), prompt.user, system=prompt.system, tag="check_before_finalize",
                           max_tool_calls=steps)
    run.check_report = (text or "").strip()[-REPORT_CHARS:]
    run.ctx.trace.log("check_before_finalize", chars=len(text or ""), text=run.check_report)
    return used
