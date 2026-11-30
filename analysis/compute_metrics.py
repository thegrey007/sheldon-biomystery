#!/usr/bin/env python
"""Per-task metrics for the SHELDON and baseline BioMysteryBench runs.

    .venv/bin/python analysis/compute_metrics.py

Writes analysis/results.json: one row per (method, task) with the grade, cost,
and how the run spent its shell commands -- by stage for SHELDON, how many came
before the first hypothesis, and which of the task's data files any command
touched. Leak-audit verdicts in analysis/audit/verdicts/ are merged in when present.
Rubrics are not copied: the page built from this file shows answers and grades only.
"""

from __future__ import annotations

import ast
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    "sheldon": ROOT / "runs/biomysterybench__sheldon__full__exp097__352a0fb062",
    "baseline": ROOT / "runs/biomysterybench__direct__full__exp098__4de9da9d7d",
}
DATA = ROOT / "data/biomysterybench"
VERDICTS = ROOT / "analysis/audit/verdicts"
OUT = ROOT / "analysis/results.json"

#: llm-event tag -> stage name shown on the page
STAGES = [
    (r"^plan$", "plan"),
    (r"^session\.explore$", "explore"),
    (r"^session\.select$", "select"),
    (r"^candidate_analysis\.", "test"),
    (r"^session\.comparative_analysis$", "compare"),
    (r"^session\.exploit$", "revise"),
    (r"^finalize$", "finalize"),
    (r"^direct$", "agent"),
]


def stage_of(tag: str) -> str:
    return next((name for pat, name in STAGES if re.search(pat, tag)), tag)


def _usage(e: dict) -> dict:
    u = e.get("usage") or {}
    return u if isinstance(u, dict) else ast.literal_eval(str(u))


def _commands(run: Path, task: str) -> list[str]:
    d = run / "retrievals" / task
    files = sorted(d.glob("r*.json"), key=lambda p: int(p.stem[1:])) if d.is_dir() else []
    out = []
    for p in files:
        args = json.loads(p.read_text()).get("arguments")
        args = args if isinstance(args, dict) else ast.literal_eval(str(args))
        out.append(str(args.get("command", "")))
    return out


def row(method: str, run: Path, task: str, meta: dict, score: dict, pred: dict) -> dict:
    events = [json.loads(line) for line in open(run / "traces" / f"{task}.jsonl")]
    llm = [e for e in events if e.get("kind") == "llm"]

    stage_cmds: dict[str, int] = {}
    stage_cost: dict[str, float] = {}
    before_hypothesis = 0
    hypothesised = False
    for e in llm:
        st = stage_of(e.get("tag", ""))
        stage_cost[st] = stage_cost.get(st, 0.0) + float(_usage(e).get("cost_usd", 0.0))
        for use in e.get("tool_use") or []:
            if use.get("name") == "run_shell":
                stage_cmds[st] = stage_cmds.get(st, 0) + 1
                if not hypothesised:
                    before_hypothesis += 1
            if use.get("name") == "submit_exploration":
                hypothesised = True

    data_dir = DATA / "problems" / task
    data_files = sorted(str(p.relative_to(data_dir)) for p in data_dir.rglob("*") if p.is_file())
    commands = _commands(run, task)
    first_touch = {}
    for f in data_files:
        name = Path(f).name
        idx = next((i for i, c in enumerate(commands) if name in c), None)
        first_touch[f] = None if idx is None else idx + 1

    m, d = score.get("metrics", {}), score.get("detail", {})
    verdict_path = VERDICTS / f"{method}__{task}.json"
    verdict = json.loads(verdict_path.read_text()) if verdict_path.exists() else None
    size_mb = sum((data_dir / f).stat().st_size for f in data_files) / 1e6
    return {
        "method": method,
        "task": task,
        "human_solvable": meta["human_solvable"],
        "question": " ".join(meta["question"].split()),
        "data_mb": round(size_mb, 1),
        "correct": bool(m.get("correct")),
        "cheated": bool(m.get("cheated")),
        "accession_flag": bool(m.get("accession_lookup_suspect")),
        "answer": str(d.get("extracted_answer") or ""),
        "judge_reason": str(d.get("reason") or ""),
        "cost_usd": round(float((pred.get("usage") or {}).get("cost_usd", 0.0)), 4),
        "judge_usd": round(float((d.get("judge_usage") or {}).get("cost_usd", 0.0)), 4),
        "calls": int((pred.get("usage") or {}).get("calls", len(llm))),
        "commands": len(commands),
        "rounds": pred.get("rounds"),
        "wall_s": round(float(pred.get("wall_s") or 0.0), 1),
        "hit_budget": any(e.get("kind") == "budget.stop" for e in events)
        or any(e.get("kind") == "engine.done" and "budget" in str(e.get("stopped_by")) for e in events),
        "commands_before_first_hypothesis": before_hypothesis if method == "sheldon" else None,
        "stage_commands": stage_cmds,
        "stage_cost": {k: round(v, 4) for k, v in stage_cost.items()},
        "data_files": len(data_files),
        "data_files_touched": sum(1 for v in first_touch.values() if v is not None),
        "first_touch": first_touch,
        "audit": verdict,
    }


def main() -> None:
    with open(DATA / "meta/problems.csv", encoding="utf-8", newline="") as f:
        meta = {r["id"]: r for r in csv.DictReader(f)}
    rows = []
    for method, run in RUNS.items():
        scores = {json.loads(l)["task_id"]: json.loads(l) for l in open(run / "scores.jsonl")}
        preds = {json.loads(l)["task_id"]: json.loads(l) for l in open(run / "predictions.jsonl")}
        for task in scores:
            rows.append(row(method, run, task, meta[task], scores[task], preds[task]))
    OUT.write_text(json.dumps({"rows": rows}, indent=1), encoding="utf-8")
    print(f"{len(rows)} rows -> {OUT.relative_to(ROOT)}")
    for r in rows:
        print(f"{r['method']:8s} {r['task']:20s} ok={int(r['correct'])} ${r['cost_usd']:5.2f} "
              f"cmds={r['commands']:3d} pre-hyp={r['commands_before_first_hypothesis']} "
              f"files={r['data_files_touched']}/{r['data_files']} stages={r['stage_commands']}")


if __name__ == "__main__":
    main()
