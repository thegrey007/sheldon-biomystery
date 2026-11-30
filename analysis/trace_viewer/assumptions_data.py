#!/usr/bin/env python
"""Arms B, C, D of the assumption-tagging experiment -> assumptions.json.

    B  assumptions: true                         (observations shared)
    C  observations: attached                    (no assumptions)
    D  observations: attached + assumptions: true

One run per arm per task, Haiku 4.5, $1 cap + $0.25 finalize allowance,
batched candidate analysis, Opus 5.5 judge. Everything is read from the run
folders: predictions, scores, and the trace's final state and events.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "assumptions.json"
DATA = ROOT / "data" / "biomysterybench" / "meta"

ARMS = {
    "b": ("bmb-b-assumptions", "B · assumptions", "Assumption tags, observations shared"),
    "c": ("bmb-c-attached", "C · attached", "Observations attached to their hypothesis, no assumption tags"),
    "d": ("bmb-d-attached-assumptions", "D · attached + assumptions", "Both"),
    # the same three arms, hb003 only, with a $3 cap instead of $1
    "b3": ("bmb-b-hb003-3usd", "B · $3", "Arm B, hb003 only, $3 cap"),
    "c3": ("bmb-c-hb003-3usd", "C · $3", "Arm C, hb003 only, $3 cap"),
    "d3": ("bmb-d-hb003-3usd", "D · $3", "Arm D, hb003 only, $3 cap"),
    # the same, plus `predictions: true`
    "c3p": ("bmb-c-hb003-3usd-predictions", "C · $3 + predictions", "Arm C + predictions, hb003 only, $3 cap"),
    "d3p": ("bmb-d-hb003-3usd-predictions", "D · $3 + predictions", "Arm D + predictions, hb003 only, $3 cap"),
    # the same two on Opus 5.5 (medium effort), with the if/then + rival prediction wording
    "c3po": ("bmb-c-hb003-3usd-predictions-opus", "C · $3 + predictions · Opus",
             "Arm C + predictions on Opus 5.5 (medium effort), hb003 only, $3 cap"),
    "d3po": ("bmb-d-hb003-3usd-predictions-opus", "D · $3 + predictions · Opus",
             "Arm D + predictions on Opus 5.5 (medium effort), hb003 only, $3 cap"),
}
#: arms that ran on a subset of the tasks
ARM_TASKS = {k: ["hb003"] for k in ("b3", "c3", "d3", "c3p", "d3p", "c3po", "d3po")}
TASKS = ["hb041", "hb048", "hb003", "recn4p43tkgazjeqy", "recoyp6qrymldcjle", "hb030",
         "recx4bsaa5zoxy3nv", "hb021", "hb028", "recsvhviava5okg19"]
TOPIC = {"hb028": "Shared disease (metabolomics)", "recsvhviava5okg19": "Top SBS signature"}
NO_ANSWER = re.compile(r"^\s*(none|no |unable|i cannot|i need to|cannot|analysis initiated|$)", re.I)


def _folder(tag: str) -> Path:
    hits = sorted((ROOT / "runs").glob(f"biomysterybench__sheldon__full__{tag}__*"))
    if len(hits) != 1:
        raise SystemExit(f"{tag}: expected one run folder, found {len(hits)}")
    return hits[0]


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def _gold() -> dict[str, str]:
    hints = json.loads((DATA / "gold_hints.json").read_text())
    rows = {r["id"]: r for r in csv.DictReader((DATA / "problems.csv").open())}
    out = {}
    for t in TASKS:
        g = hints.get(t)
        if not g:
            # "The answer is Type 2 Diabetes Score 1.0 if ..." / "... signature ID: SBS3 Score 1.0 ..."
            m = re.search(r"answer is(?:.*?ID:)?\s*(.+?)\s+Score\s+1", rows[t]["answer_rubric"], re.I)
            g = m.group(1).strip() if m else rows[t]["answer_rubric"][:80]
        out[t] = g
    return out


def _topics() -> dict[str, str]:
    hl = json.loads((Path(__file__).parent / "highlights.json").read_text())["tasks"]
    return {t: hl[t]["topic"] if t in hl else TOPIC[t] for t in TASKS}


def _merge_obs(observations: list[dict]) -> tuple[list[dict], dict[str, str]]:
    """Attached mode files one finding as a copy under each hypothesis it bears
    on (o1 under h1, o2 under h2, same text). Fold the copies back into one."""
    out: dict[tuple, dict] = {}
    alias: dict[str, str] = {}
    for o in observations:
        key = (o.get("round"), o.get("origin"), o.get("content", "").strip())
        m = out.get(key)
        if m is None:
            m = out[key] = {"id": o["id"], "ids": [], "round": o.get("round"), "origin": o.get("origin"),
                            "content": o.get("content", ""), "region": o.get("region", ""),
                            "verdicts": {}, "rests_on": []}
        m["ids"].append(o["id"])
        alias[o["id"]] = m["id"]
        for h, v in (o.get("verdicts") or {}).items():
            m["verdicts"][h] = {"relation": v.get("relation", ""), "why": v.get("why", "")}
        for a in o.get("rests_on") or []:
            if a not in m["rests_on"]:
                m["rests_on"].append(a)
    return list(out.values()), alias


def flow(trace: list[dict], final: dict) -> dict:
    """The run round by round: what each step added, in the order it happened."""
    hyps = {h["id"]: h for h in final.get("hypotheses") or []}
    plan = next((e.get("requirements") or [] for e in trace if e["kind"] == "plan"), [])
    rounds: dict[int, dict] = {}
    cur = 0

    def R(n: int) -> dict:
        return rounds.setdefault(n, {"r": n, "explore": [], "select": None, "tested": [], "compare": None,
                                     "revise": None, "budget": [], "merge": []})
    for e in trace:
        k = e["kind"]
        if isinstance(e.get("round"), int):
            cur = e["round"]
        if k == "explore.done":
            R(cur)["explore"] = e.get("added") or []
        elif k == "select.done":
            R(cur)["select"] = {"chosen": e.get("chosen") or [], "reasoning": e.get("reasoning", "")}
        elif k == "candidate_analysis.done":
            R(cur)["tested"].append({"id": e.get("hypothesis"), "final": e.get("final"), "stop": e.get("stop")})
        elif k == "comparative_analysis.done":
            R(cur)["compare"] = {"summary": e.get("summary", "")}
        elif k == "exploit.done":
            R(cur)["revise"] = {x: e.get(x) or [] for x in ("keep", "repair", "refine", "shelve")}
        elif k == "budget.stop" and cur:
            R(cur)["budget"].append(e.get("where", ""))
        elif k == "merge.done":
            R(cur)["merge"] = e.get("merged") or []
        elif k == "comparative_analysis.skipped":
            R(cur)["compare"] = {"summary": "", "skipped": True}
    for h in hyps.values():
        n = int(h.get("born") or 0)
        if h.get("parent") and n:
            rv = R(n)["revise"] or {}
            where = "revise" if h["parent"] in (rv.get("refine", []) + rv.get("repair", [])) else "test"
            R(n).setdefault("children", []).append({"id": h["id"], "where": where})
    fin = next((e for e in reversed(trace) if e["kind"] == "finalize"), {})
    return {"plan": plan, "rounds": [rounds[n] for n in sorted(rounds)],
            "final": {"answer": fin.get("answer", ""), "stopped_by": fin.get("stopped_by", ""),
                      "recovered": any(e["kind"] == "finalize.recovered" for e in trace)}}


def run(arm: str, task: str, pred: dict, score: dict, trace: list[dict]) -> dict:
    final = next((e for e in reversed(trace) if e["kind"] == "sheldon.final"), {})
    hyps = final.get("hypotheses") or []
    holders: dict[str, list[str]] = {}
    for h in hyps:
        for a in h.get("assumptions") or []:
            holders.setdefault(a, []).append(h["id"])
    live = [h["id"] for h in hyps if h.get("status") != "shelved"]
    ledger = []
    for a in final.get("assumptions") or []:
        ledger.append({
            "id": a["id"], "text": a["text"], "round": a.get("round"), "status": a.get("status", "untested"),
            "holders": holders.get(a["id"], []),
            "shared": len(live) > 1 and all(h in holders.get(a["id"], []) for h in live),
            "checks": [{"round": c.get("round"), "status": c.get("status"), "why": c.get("why", ""),
                        "origin": c.get("origin", "")} for c in a.get("checks") or []],
        })
    obs, alias = _merge_obs(final.get("observations") or [])
    det = score.get("detail") or {}
    extracted = str(det.get("extracted_answer") or "")
    answer = (pred.get("answer") or "").strip()
    usage = pred.get("usage") or {}
    err = pred.get("error")
    recovered = any(e["kind"] == "finalize.recovered" for e in trace)
    return {
        "arm": arm, "task": task,
        "answer": answer[-300:] if len(answer) > 300 else answer,
        "extracted": extracted,
        "correct": bool(score.get("score")),
        "cheated": bool((score.get("metrics") or {}).get("cheated")),
        "answered": not err and not NO_ANSWER.match(extracted or answer),
        "error": (err or "").split("\n")[0][:140],
        "recovered": recovered,
        "usd": round(float(usage.get("cost_usd") or 0), 3),
        "rounds": pred.get("rounds") or 0,
        "minutes": round((pred.get("wall_s") or 0) / 60, 1),
        "stop": final.get("stop_reason") or "",
        "judge": str(det.get("reason") or "")[:400],
        "hyps": [{"id": h["id"], "statement": h["statement"], "rationale": h.get("rationale", ""),
                  "status": h.get("status", ""), "parent": h.get("parent", ""), "born": h.get("born"),
                  "touched": h.get("touched"), "notes": h.get("notes", ""), "reason": h.get("reason", ""),
                  "repair": h.get("repair", ""), "assumptions": h.get("assumptions") or [],
                  "predictions": h.get("predictions") or []} for h in hyps],
        "obs": obs, "alias": alias,
        "preds": [{"id": x["id"], "text": x["text"], "hypothesis": x.get("hypothesis", ""), "round": x.get("round"),
                   "status": x.get("status", "unchecked"),
                   "checks": [{"round": c.get("round"), "status": c.get("status"), "why": c.get("why", ""),
                               "origin": c.get("origin", "")} for c in x.get("checks") or []]}
                  for x in final.get("predictions") or []],
        "flow": flow(trace, final),
        "ledger": ledger,
        "links": sum(len(e.get("added") or []) for e in trace if e["kind"] == "assumption.link"),
    }


def main() -> None:
    runs = []
    for arm, (tag, *_rest) in ARMS.items():
        hits = sorted((ROOT / "runs").glob(f"biomysterybench__sheldon__full__{tag}__*"))
        if arm in ARM_TASKS and not (hits and _jsonl(hits[0] / "predictions.jsonl")):
            continue  # not run yet, or still running
        folder = _folder(tag)
        preds = {p["task_id"]: p for p in _jsonl(folder / "predictions.jsonl")}
        scores = {s["task_id"]: s for s in _jsonl(folder / "scores.jsonl")}
        for t in ARM_TASKS.get(arm, TASKS):
            runs.append(run(arm, t, preds.get(t, {}), scores.get(t, {}),
                            _jsonl(folder / "traces" / f"{t}.jsonl")))
    out = {
        "arms": [{"key": k, "label": v[1], "desc": v[2], "base": k[0], "budget": 3.0 if k in ARM_TASKS else 1.0,
                  "predict": "p" in k[2:], "opus": k.endswith("o")}
                 for k, v in ARMS.items() if any(r["arm"] == k for r in runs)],
        "tasks": [{"id": t, "topic": tp, "gold": g} for (t, tp), g in zip(_topics().items(), _gold().values())],
        "runs": runs,
        "setup": "Haiku 4.5 · SHELDON session mode, batched candidate analysis · 4 rounds max · $1 cap + $0.25 "
                 "finalize allowance · 1 run per arm per task · Opus 5.5 judge · B·$3, C·$3, D·$3: the same arms "
                 "on hb003 only, $3 cap, cache off · + predictions: each hypothesis also states downstream consequences to check · · Opus: the same on Opus 5.5, medium effort, if/then + rival wording",
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for arm in ARMS:
        rs = [r for r in runs if r["arm"] == arm]
        print(arm, f"correct={sum(r['correct'] for r in rs)}/{len(rs)} answered={sum(r['answered'] for r in rs)} "
              f"errors={sum(bool(r['error']) for r in rs)} usd={sum(r['usd'] for r in rs):.2f} "
              f"assumptions={sum(len(r['ledger']) for r in rs)}")


if __name__ == "__main__":
    main()
