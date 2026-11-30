#!/usr/bin/env python
"""Hand-in failures in the assumption arms -> handin.json.

A test call (candidate analysis) ends by handing in a form: observations, each
with a verdict naming the hypotheses it bears on. SHELDON keeps only what is on
that form. This counts, for every test call in the arm runs, how many of the
hypotheses it was given came back with evidence, and why the rest did not:

    never_submitted  the model stopped without calling the submit tool; the
                     recovery call (which sees only its closing notes, not its
                     shell output) wrote no verdict for it
    wrapped          the submit tool was called with the whole form nested
                     under an extra key ("parameter"), so every field reads empty
    pasted           the observations list was written out as one block of text
    budget           the run's money ran out mid-call; nothing is saved
    no_verdict       handed in properly, but no observation named this one

It also counts explore hand-ins that stored no hypotheses (never submitted,
wrapped, pasted as text, or regions only with no hypotheses field).
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from assumptions_data import ARM_TASKS, ARMS, TASKS, _folder, _jsonl

OUT = Path(__file__).parent / "handin.json"
SUBMIT = {"submit_local_batch", "submit_local"}


def _submits(llms: list[dict], names: set[str]) -> list[dict]:
    return [t.get("input") for e in llms for t in (e.get("tool_use") or [])
            if isinstance(t, dict) and t.get("name") in names]


def _format_fault(inp, field: str) -> str | None:
    """Why SHELDON cannot read this hand-in's `field`, or None if it can."""
    if isinstance(inp, dict) and set(inp) == {"parameter"}:
        return "wrapped"  # the whole form nested under an extra key
    v = inp.get(field) if isinstance(inp, dict) else None
    if isinstance(v, str) and v.strip():
        return "pasted"  # a list written out as one block of text
    if v is None:
        return "missing"
    return None


def _cause(stopped_by: str, submits: list, recovered: bool) -> str:
    if stopped_by == "budget":
        return "budget"
    faults = [f for f in (_format_fault(x, "observations") for x in submits) if f]
    if faults:
        return faults[-1]
    if not submits or recovered:
        return "never_submitted"
    return "no_verdict"


def calls_of(ev: list[dict]) -> tuple[list[dict], list[dict]]:
    """Every test call and every explore hand-in in one task's trace, in order."""
    calls, explores = [], []
    cur, llms, shells = None, [], 0
    recovered: set[str] = set()
    single: dict[str, dict] = {}
    unj: dict[tuple, list[str]] = defaultdict(list)
    for e in ev:
        if e.get("kind") == "candidate_analysis.unjudged":
            unj[(e["round"], e["iteration"])].append(e["hypothesis"])
    pend_explore: list[dict] = []
    for e in ev:
        k, tag = e.get("kind"), str(e.get("tag", ""))
        if k == "llm":
            if tag != cur:
                cur = tag
            if tag.startswith("candidate_analysis.") and not tag.startswith("candidate_analysis.batch"):
                c = single.setdefault(tag, {"llms": [], "shells": 0})
                c["llms"].append(e)
            elif tag.startswith("candidate_analysis.batch"):
                llms.append(e)
            if "explore" in tag:
                pend_explore.append(e)
            continue
        if k == "tool":
            if cur and cur.startswith("candidate_analysis.batch"):
                shells += 1
            elif cur in single:
                single[cur]["shells"] += 1
            continue
        if k == "candidate_analysis.recovered":
            recovered.add(e.get("tag", ""))
            continue
        if k == "candidate_analysis.batch":
            hs, missing = e["hypotheses"], unj.get((e["round"], e["iteration"]), [])
            subs = _submits(llms, SUBMIT)
            rec = any(t.startswith("candidate_analysis.batch") for t in recovered)
            calls.append({
                "round": e["round"], "iteration": e["iteration"], "kind": "batch",
                "n": len(hs), "judged": len(hs) - len(missing), "stopped_by": e["stopped_by"],
                "cause": _cause(e["stopped_by"], subs, rec) if missing else None,
                "usd": round(sum((x.get("usage") or {}).get("cost_usd", 0) for x in llms), 4),
                "shells": shells, "observations": len(e.get("observations") or []),
            })
            llms, shells = [], 0
            recovered = {t for t in recovered if not t.startswith("candidate_analysis.batch")}
            continue
        if k == "candidate_analysis.iteration" and not e.get("batch"):
            # the call tagged candidate_analysis.<id>.<i> that has not been matched yet
            tag_ = next((t for t, c in single.items() if "done" not in c and t.endswith(f".{e['iteration']}")), None)
            if tag_ is None:
                continue
            c = single[tag_]
            c["done"] = True
            filed = len(e.get("observations") or [])
            subs = _submits(c["llms"], SUBMIT)
            calls.append({
                "round": e["round"], "iteration": e["iteration"], "kind": "single",
                "n": 1, "judged": 1 if filed else 0, "stopped_by": e.get("stopped_by"),
                "cause": None if filed else _cause(e.get("stopped_by") or "", subs, tag_ in recovered),
                "usd": round(sum((x.get("usage") or {}).get("cost_usd", 0) for x in c["llms"]), 4),
                "shells": c["shells"], "observations": filed,
            })
            continue
        if k == "explore.done":
            subs = _submits(pend_explore, {"submit_exploration"})
            added = len(e.get("added") or [])
            if added:
                fault = None
            elif not subs:
                fault = "never_submitted"
            elif any(isinstance(x, dict) and set(x) == {"parameter"} for x in subs):
                fault = "wrapped"
            elif any(isinstance(x, dict) and any(isinstance(v, str) and v.strip() for v in x.values()) for x in subs):
                fault = "pasted"
            elif all(isinstance(x, dict) and not x.get("hypotheses") for x in subs):
                fault = "regions_only"
            else:
                fault = "other"
            explores.append({"round": e.get("round"), "added": added, "fault": fault,
                             "usd": round(sum((x.get("usage") or {}).get("cost_usd", 0) for x in pend_explore), 4)})
            pend_explore = []
    return calls, explores


def main() -> None:
    rows, cells = [], []
    for key, (tag, label, _desc) in ARMS.items():
        folder = _folder(tag)
        scores = {x["task_id"]: x for x in _jsonl(folder / "scores.jsonl")}
        for task in ARM_TASKS.get(key, TASKS):
            ev = _jsonl(folder / "traces" / f"{task}.jsonl")
            if not ev:
                continue
            calls, explores = calls_of(ev)
            spent = sum((e.get("usage") or {}).get("cost_usd", 0) for e in ev if e.get("kind") == "llm")
            for c in calls:
                rows.append({"arm": key, "task": task, **c})
            cells.append({
                "arm": key, "task": task, "usd": round(spent, 4),
                "calls": len(calls), "failed_calls": sum(1 for c in calls if c["judged"] == 0),
                "hyps": sum(c["n"] for c in calls), "judged": sum(c["judged"] for c in calls),
                "test_usd": round(sum(c["usd"] for c in calls), 4),
                "lost_usd": round(sum(c["usd"] for c in calls if c["judged"] == 0), 4),
                "explores": len(explores), "explores_empty": sum(1 for x in explores if x["added"] == 0),
                "explore_faults": [x["fault"] for x in explores if x["fault"]],
                "tested_any": any(c["judged"] for c in calls),
                "correct": bool((scores.get(task) or {}).get("score")),
                "answer": ((scores.get(task) or {}).get("detail") or {}).get("extracted_answer", ""),
            })
    arms = [{"key": k, "label": v[1], "desc": v[2]} for k, v in ARMS.items()]
    OUT.write_text(json.dumps({"arms": arms, "calls": rows, "cells": cells}, indent=1))
    print(f"wrote {OUT}: {len(cells)} runs, {len(rows)} test calls")


if __name__ == "__main__":
    main()
