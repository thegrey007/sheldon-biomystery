#!/usr/bin/env python
"""Turn the BioMysteryBench traces into one JSON of readable steps, per method:

    direct      exp098              Opus 5.5, one agent with a shell
    sheldon     exp097              Opus 5.5, SHELDON
    haiku       exp101haikucontrol  Haiku 4.5, SHELDON (4 tasks)
    haiku_gold  exp100goldhaiku     Haiku 4.5, SHELDON, gold answer in the prompt (4 tasks)


    python3 analysis/trace_viewer/extract.py

The model's own thinking is stored only as redacted_thinking (encrypted), so the
readable reasoning is what the model wrote out: SHELDON's submitted hypotheses,
observations, revisions and final answer, and direct's visible text and final
answer. Every shell command is matched to its retrievals/<task>/rN.json record,
so the ids SHELDON cites ("sources": ["r26"]) point at real steps.

Writes analysis/trace_viewer/steps.json. Rubrics are not copied.
"""

from __future__ import annotations

import ast
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from runs_map import RUN_OF, STATUS, T8, tries_of  # noqa: E402
STAGES = [(r"^plan$", "plan"), (r"^session\.explore$", "explore"), (r"^session\.select$", "select"),
          (r"^candidate_analysis\.", "test"), (r"^session\.comparative_analysis$", "compare"),
          (r"^session\.exploit$", "revise"), (r"^finalize$", "finalize"), (r"^direct$", "agent")]
RESULTS = ROOT / "analysis/results.json"
OUT = Path(__file__).with_name("steps.json")
OUTPUT_CHARS = 50000  # full outputs; the largest is ~40k chars
COMMAND_CHARS = 1600


def _lit(v):
    if isinstance(v, (dict, list)) or v is None:
        return v
    try:
        return ast.literal_eval(str(v))
    except (ValueError, SyntaxError):
        return v


def _decode(inp: dict) -> dict:
    """A submit call's arguments with fields sent as JSON text decoded. Haiku
    sometimes packs the whole object into its first field as one string."""
    out = {}
    for k, v in (inp or {}).items():
        if not isinstance(v, str):
            out[k] = v
            continue
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            try:
                out.update(json.loads(f'{{"{k}": {v}}}'))
            except json.JSONDecodeError:
                out[k] = v
    return out


def _items(v) -> list[dict]:
    """A list field as dicts; a field Haiku pasted as text is parsed if it can be, else dropped."""
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except ValueError:
            return []
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def _cut(s: str, n: int) -> tuple[str, int]:
    s = s or ""
    return (s, 0) if len(s) <= n else (s[:n], len(s) - n)


def _retrievals(run: Path, task: str) -> dict[str, list[dict]]:
    by_cmd: dict[str, list[dict]] = defaultdict(list)
    files = sorted((run / "retrievals" / task).glob("r*.json"), key=lambda p: int(p.stem[1:]))
    for p in files:
        j = json.loads(p.read_text())
        args = _lit(j.get("arguments"))
        cmd = args.get("command", "") if isinstance(args, dict) else str(args)
        by_cmd[cmd].append(j)
    return by_cmd


def _shell_step(tu: dict, rets: dict[str, list[dict]]) -> dict:
    cmd = tu["input"].get("command", "")
    rec = rets[cmd].pop(0) if rets.get(cmd) else {}
    out, more = _cut(rec.get("summary", ""), OUTPUT_CHARS)
    c, cmore = _cut(cmd, COMMAND_CHARS)
    return {"type": "shell", "rid": rec.get("id", ""), "command": c, "command_more": cmore,
            "output": out, "output_more": more, "ok": rec.get("ok", True)}


def _cost(r: dict) -> float:
    u = _lit(r.get("usage")) or {}
    return float(u.get("cost_usd", 0) or 0) if isinstance(u, dict) else 0.0


# ---------------------------------------------------------------- direct

def direct_steps(run: Path, task: str) -> list[dict]:
    rows = [json.loads(l) for l in (run / "traces" / f"{task}.jsonl").open()]
    rets = _retrievals(run, task)
    steps: list[dict] = []
    llm = [r for r in rows if r["kind"] == "llm"]
    for i, r in enumerate(llm):
        last = i == len(llm) - 1 and not r.get("tool_use")
        if r.get("text"):
            steps.append({"type": "final" if last else "text", "text": r["text"], "cost": _cost(r)})
        for tu in _lit(r.get("tool_use")) or []:
            if tu["name"] == "run_shell":
                s = _shell_step(tu, rets)
                s["cost"] = _cost(r)
                steps.append(s)
    return [{"group": "agent", "label": "Single agent with a shell", "steps": steps}]


# ---------------------------------------------------------------- sheldon

def _stage(tag: str) -> tuple[str, str]:
    """(stage, hypothesis id or '')"""
    if tag == "plan":
        return "plan", ""
    if tag == "finalize":
        return "finalize", ""
    m = re.match(r"candidate_analysis\.(h\d+)\.", tag)
    if m:
        return "test", m.group(1)
    return tag.replace("session.", ""), ""


def _obs(o: dict) -> dict:
    return {"region": o.get("region", ""), "content": o.get("content", ""),
            "sources": o.get("sources") or [],
            "verdicts": [{"h": v.get("hypothesis", ""), "rel": v.get("relation", ""), "why": v.get("why", "")}
                         for v in (o.get("verdicts") or [])]}


def sheldon_steps(run: Path, task: str) -> tuple[list[dict], list[dict]]:
    rows = [json.loads(l) for l in (run / "traces" / f"{task}.jsonl").open()]
    rets = _retrievals(run, task)
    final = next((r for r in rows if r["kind"] == "sheldon.final"), {"hypotheses": [], "round": 1, "stop_reason": "crashed"})
    hyps = {h["id"]: h for h in final["hypotheses"]}

    groups: dict[tuple, dict] = {}
    order: list[tuple] = []
    rnd = 1

    def group(stage: str, h: str = "") -> dict:
        key = (0 if stage == "finalize" else rnd, stage, h)
        if key not in groups:
            label = {
                "plan": "Plan: read the task's requirements",
                "explore": "Explore the data and propose hypotheses",
                "test": f"Test {h}",
                "comparative_analysis": "Compare hypotheses against the evidence",
                "exploit": "Revise: keep, refine or shelve hypotheses",
                "select": "Select which hypotheses to test next",
                "finalize": "Final answer",
            }.get(stage, stage)
            groups[key] = {"group": stage, "round": rnd, "h": h, "label": label, "steps": []}
            if stage == "test" and h in hyps:
                groups[key]["h_statement"] = hyps[h]["statement"]
                groups[key]["h_status"] = hyps[h]["status"]
            order.append(key)
        return groups[key]

    for r in rows:
        k = r["kind"]
        if k == "plan":
            group("plan")["steps"].append({"type": "plan", "requirements": r.get("requirements", [])})
        elif k == "llm":
            stage, h = _stage(r["tag"])
            if stage == "plan":
                continue  # the parsed requirements come from the plan event
            g = group(stage, h)
            if r.get("text") and stage == "finalize":
                g["steps"].append({"type": "final", "text": r["text"], "cost": _cost(r)})
            elif r.get("text"):
                g["steps"].append({"type": "text", "text": r["text"], "cost": _cost(r)})
            for tu in _lit(r.get("tool_use")) or []:
                name, inp = tu["name"], _decode(tu["input"])
                if name == "run_shell":
                    s = _shell_step(tu, rets)
                    s["cost"] = _cost(r)
                    g["steps"].append(s)
                elif name == "submit_exploration":
                    g["steps"].append({"type": "hypotheses", "cost": _cost(r),
                                       "hypotheses": [{"statement": x.get("statement", ""),
                                                       "rationale": x.get("rationale", ""),
                                                       "region": x.get("region", "")}
                                                      for x in _items(inp.get("hypotheses"))],
                                       "h_regions": [x.get("name", "") for x in _items(inp.get("hypothesis_regions"))],
                                       "o_regions": [x.get("name", "") for x in _items(inp.get("observation_regions"))]})
                elif name == "submit_local":
                    g["steps"].append({"type": "local", "cost": _cost(r),
                                       "observations": [_obs(o) for o in inp.get("observations", []) if isinstance(o, dict)],
                                       "statement": inp.get("statement", ""), "rationale": inp.get("rationale", ""),
                                       "notes": inp.get("notes", ""), "basis": inp.get("revision_basis", "")})
                elif name == "submit_evidence":
                    g["steps"].append({"type": "evidence", "cost": _cost(r), "summary": inp.get("summary", ""),
                                       "observations": [_obs(o) for o in inp.get("observations", []) if isinstance(o, dict)]})
                elif name == "submit_revision":
                    g["steps"].append({"type": "revision_ops", "cost": _cost(r), "ops": inp.get("ops", [])})
                elif name == "submit_selection":
                    g["steps"].append({"type": "selection", "cost": _cost(r),
                                       "reasoning": inp.get("reasoning", ""), "chosen": inp.get("chosen", [])})
        elif k == "error":
            group("explore" if not any(g["group"] != "explore" for g in groups.values()) else "finalize")["steps"].append(
                {"type": "error", "error": str(r.get("error", ""))[:600]})
        elif k == "explore.done" and not r.get("added"):
            for st in reversed(group("explore")["steps"]):
                if st["type"] == "hypotheses":
                    st["lost"] = True
                    break
        elif k == "candidate_analysis.revision":
            group("test", r["hypothesis"])["steps"].append(
                {"type": "revised", "child": r.get("child", ""), "accepted": r.get("accepted")})
        elif k == "engine.done" and r.get("stopped_by") == "budget":
            stage, h = _stage(r.get("tag", ""))
            if stage == "test":
                group("test", h)["steps"].append({"type": "budget", "where": "mid_test"})
        elif k == "candidate_analysis.done":
            if r.get("stop") == "budget":
                group("test", r["hypothesis"])["steps"].append({"type": "budget", "where": "after_test"})
        elif k == "budget.stop":
            stage = {"comparative_analysis": "comparative_analysis", "exploit": "exploit"}.get(r["where"], r["where"])
            group(stage)["steps"].append({"type": "budget", "where": r["where"]})
        elif k == "round.done":
            rnd += 1

    out = [groups[k] for k in order]
    hyp_list = [{"id": h["id"], "statement": h["statement"], "status": h["status"], "parent": h["parent"],
                 "round": h["born"]} for h in final["hypotheses"]]
    return out, hyp_list


def _stats(run: Path, task: str) -> dict:
    """Grade, answer, spend and timing for runs that results.json does not cover."""
    rows = [json.loads(l) for l in (run / "traces" / f"{task}.jsonl").open()]
    score = next(json.loads(l) for l in (run / "scores.jsonl").open() if json.loads(l)["task_id"] == task)
    pred = next(json.loads(l) for l in (run / "predictions.jsonl").open() if json.loads(l)["task_id"] == task)
    sc: dict[str, float] = {}
    for r in rows:
        if r["kind"] == "llm":
            st = next((n for p, n in STAGES if re.search(p, r.get("tag") or "")), r.get("tag"))
            sc[st] = sc.get(st, 0.0) + _cost(r)
    det = score.get("detail", {})
    if isinstance(det, str):
        det = {}
    return {"answer": det.get("extracted_answer", "") or (pred.get("answer") or ""), "correct": bool(score["metrics"].get("correct")),
            "cheated": bool(score["metrics"].get("cheated")), "cost": round(sum(sc.values()), 4),
            "commands": sum(1 for r in rows if r["kind"] == "tool"), "minutes": round(float(pred.get("wall_s") or 0) / 60, 1),
            "hit_budget": any(r["kind"] == "budget.stop" for r in rows), "judge": det.get("reason", ""),
            "stage_cost": {k: round(v, 4) for k, v in sc.items()}}


def main() -> None:
    res = {(r["method"], r["task"]): r for r in json.loads(RESULTS.read_text())["rows"]}
    tasks = T8
    data = []
    for t in tasks:
        entry = {"task": t, "methods": []}
        for method, by_task in RUN_OF.items():
            run = by_task.get(t)
            if run is None or not (run / "traces" / f"{t}.jsonl").exists():
                continue
            if method in ("direct", "sheldon"):
                r = res[("sheldon" if method == "sheldon" else "baseline", t)]
                entry["question"] = r["question"]
                entry["human_solvable"] = r["human_solvable"]
                entry["data_mb"] = r["data_mb"]
                info = {"answer": r["answer"], "correct": r["correct"], "cheated": False, "cost": r["cost_usd"],
                        "commands": r["commands"], "minutes": round(r["wall_s"] / 60, 1),
                        "hit_budget": r.get("hit_budget", False), "judge": r["judge_reason"],
                        "stage_cost": r.get("stage_cost", {})}
            else:
                info = _stats(run, t)
            if method == "direct":
                groups, hyps = direct_steps(run, t), []
            else:
                groups, hyps = sheldon_steps(run, t)
            entry[method] = {**info, "groups": groups, "hypotheses": hyps, "run": run.name,
                             "status": STATUS.get((method, t), "ok"), "tries": tries_of(method, t)}
            entry["methods"].append(method)
        data.append(entry)
    OUT.write_text(json.dumps(data, ensure_ascii=False))
    n = sum(len(g["steps"]) for e in data for m in e["methods"] for g in e[m]["groups"])
    print(f"wrote {OUT} ({OUT.stat().st_size/1e6:.2f} MB, {n} steps)")
    for e in data:
        print(e["task"][:10], {m: (e[m]["answer"][:20], e[m]["correct"], e[m]["cost"], e[m]["commands"],
                                   sum(len(g["steps"]) for g in e[m]["groups"])) for m in e["methods"]})


if __name__ == "__main__":
    main()
