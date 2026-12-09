"""`check_before_final`: before the final step of `finalize: contenders`, one call with tools compares the
candidates, runs the computations that tell them apart and writes a report. The report goes to the final step
beside its usual inputs. The check changes no chance and removes no piece.

The analyses' reports come from the state (`State.analysis_reports`); a state saved before that field existed has
none, so they are read from the trace of the run it was resumed from.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sheldon.core.types import Usage
from sheldon.methods.base import answer_format_hint, ask
from sheldon.methods.sheldon import final_contenders as fc
from sheldon.methods.sheldon.contenders import REPORT_CHARS
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.stage import isolated

TAG = "check_before_final"

SECTION_INTRO = ("Check before the final step: a fresh analysis compared the candidates with its own commands; "
                 "its report follows. Weigh it with the tests; it does not change the chances.")

#: `check_weigh_rules`: how the final step is to weigh the report against the tests
WEIGH_INTRO = (
    "Check before the final step: a fresh analysis, by the same kind of model, compared the candidates with its own "
    "commands; its report follows. It does not change the chances. Use it as one more piece of evidence, not as "
    "the decision:\n"
    "- Its best-supported answer is a proposal. Where the report says something about the data that a test, the "
    "judge or a raw output above contradicts (a count, a value, a peak, whether something is present), look at the "
    "printed numbers on both sides and follow what they show; say which you followed.\n"
    "- A new finding in the report counts like one test: it can settle a choice that the tests leave open, but it "
    "does not outweigh several tests that point the other way.\n"
    "- Where the report says that it could not test a candidate or a part of the answer, or leaves it unresolved, "
    "decide that part as you would without the report: from the chances, the tests and the rest of the answer. Not "
    "tested is not evidence against it.")


#: `check_after_draft`: the final step answers once without the report (the draft), then once more with the draft
#: and the report, starting from the draft
REVISE_INTRO = (
    "Check before the final step: before this report existed, you answered from the material above alone; that "
    "draft and its reason come first below. Then a fresh analysis, by the same kind of model, compared the "
    "candidates with its own commands; its report follows the draft. It does not change the chances. Start from "
    "the draft, and change a part of it only for a reason about what the question asks:\n"
    "- A finding that a candidate is present, strong, or matches a reference shows that it is in the data. It "
    "makes the candidate the answer only when the question asks for no more than that. Where the question asks for "
    "more (what caused it, where it came from, what was given or done, what differs between groups), compare the "
    "evidence for that, on both sides.\n"
    "- Where the draft rests on a test result and the report says something else about the same data, look at the "
    "printed numbers on both sides and follow what they show.\n"
    "- Where the draft says that the tests leave a part open (a tie, a near tie, low confidence) and the report has "
    "a computed finding that separates the candidates, use it.\n"
    "- Where the report says that it could not test a candidate or a part, or leaves it unresolved, keep the draft "
    "for that part.\n"
    "In the reason, name each part that you changed and the reason in the draft that the report overturned.")


def draft_text(answer: str, reason: str, confidence: float) -> str:
    """The draft as the second final call reads it."""
    return f"**Your draft, without the report**\n\nAnswer: {answer}\n\nReason: {reason}\n\nConfidence: {confidence:g}"


def section_intro(run: Any) -> str:
    """The text that introduces the report to the final step (with the draft under `check_after_draft`)."""
    if run.param("check_after_draft", False) and getattr(run, "check_draft", ""):
        return f"{REVISE_INTRO}\n\n{run.check_draft}\n\n**The report**"
    return WEIGH_INTRO if run.param("check_weigh_rules", False) else SECTION_INTRO


def on(run: Any) -> bool:
    return bool(run.param("check_before_final", False))


def parse_events(text: str) -> list[dict[str, Any]]:
    """The JSON objects in a trace file's text. A line can hold two objects written together."""
    decoder, out = json.JSONDecoder(), []
    for line in text.splitlines():
        i = 0
        while i < len(line):
            if line[i].isspace():
                i += 1
                continue
            try:
                obj, i = decoder.raw_decode(line, i)
            except ValueError:
                break
            if isinstance(obj, dict):
                out.append(obj)
    return out


def reports_from_trace(run_dir: Path, task_id: str) -> list[str]:
    """The reports of the `multi_angle.report` events in the trace of `run_dir`, by analyst number (the
    last event of an analyst counts). [] when the trace or the events are missing."""
    from sheldon.runner import _safe  # noqa: PLC0415

    path = Path(run_dir) / "traces" / f"{_safe(task_id)}.jsonl"
    if not path.is_file():
        return []
    by_analyst: dict[int, str] = {}
    for e in parse_events(path.read_text(encoding="utf-8", errors="replace")):
        if e.get("kind") == "multi_angle.report":
            by_analyst[int(e.get("analyst") or len(by_analyst) + 1)] = str(e.get("text") or "")
    return [by_analyst[k][-REPORT_CHARS:] for k in sorted(by_analyst)]


def analysis_reports(run: Any) -> list[str]:
    """The analyses' reports: from the state, else from the source run's trace, else none."""
    if run.state.analysis_reports:
        return list(run.state.analysis_reports)
    if run.resumed_dir is not None:
        return reports_from_trace(run.resumed_dir, run.task.id)
    return []


def check_prompt(run: Any, steps: int) -> Any:
    reports = analysis_reports(run)
    shown = "\n\n".join(f"----- Analysis {i + 1} (folder angle_{i + 1}) -----\n"
                        + (r[-REPORT_CHARS:] if r.strip() else "(no report)") for i, r in enumerate(reports))
    return render("check_before_final", question=run.task.question, answer_hint=answer_format_hint(run.ctx),
                  candidates=fc.candidates_text(run),
                  reports=shown if any(r.strip() for r in reports) else "",
                  folders=", ".join(f"angle_{i + 1}" for i in range(len(reports))), steps=steps,
                  findings_only=bool(run.param("check_findings_only", False)),
                  item_values=bool(run.param("check_item_values", False)),
                  all_items=bool(run.param("check_all_items", False)),
                  deciding_property=bool(run.param("check_deciding_property", False)))


def report_from_trace(run_dir: Path, task_id: str) -> str | None:
    """The text of the last check report in the trace of `run_dir`, or None."""
    from sheldon.runner import _safe  # noqa: PLC0415

    path = Path(run_dir) / "traces" / f"{_safe(task_id)}.jsonl"
    if not path.is_file():
        return None
    texts = [str(e.get("text") or "") for e in parse_events(path.read_text(encoding="utf-8", errors="replace"))
             if e.get("kind") == TAG]
    return texts[-1] if texts else None


async def check(run: Any) -> Usage:
    """One call with tools; its report is kept in `run.check_report` for the final step. Returns the usage.
    Under `reuse_check_report`, a replay takes the report of the run it resumes from and runs no call (none
    there: the call runs)."""
    if run.param("reuse_check_report", False) and run.resumed_dir is not None:
        kept = report_from_trace(run.resumed_dir, run.task.id)
        if kept is not None:
            run.check_report = kept.strip()[-REPORT_CHARS:]
            run.ctx.trace.log(TAG, chars=len(kept), text=run.check_report, reused=True)
            return Usage()
    if not run.ctx.budget.ok():
        return Usage()
    steps = int(run.param("check_steps", 30))
    prompt = check_prompt(run, steps)
    text, used = await ask(isolated(run.ctx), prompt.user, system=prompt.system, tag=TAG, max_tool_calls=steps)
    run.check_report = (text or "").strip()[-REPORT_CHARS:]
    run.ctx.trace.log(TAG, chars=len(text or ""), text=run.check_report)
    return used
