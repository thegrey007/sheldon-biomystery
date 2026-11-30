#!/usr/bin/env python
"""One plain-text packet per (method, task) trajectory, for the leak reviewers.

    .venv/bin/python analysis/build_audit_packets.py           # the 16 Opus runs
    .venv/bin/python analysis/build_audit_packets.py --haiku   # the 16 Haiku runs the trace audit shows

Reads the finished runs under runs/ and writes analysis/audit/packets/<method>__<task>.md:
the question and rubric, the sandbox the run declared, every shell command in order
with the start of its output, the final answer, and the files the agent left in its
workspace. A reviewer reads the packet and checks the raw trace only where it needs to.
"""

from __future__ import annotations

import ast
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    "sheldon": ROOT / "runs/biomysterybench__sheldon__full__exp097__352a0fb062",
    "baseline": ROOT / "runs/biomysterybench__direct__full__exp098__4de9da9d7d",
}
OUT = ROOT / "analysis/audit/packets"
OUTPUT_CHARS = 1500
MAX_FILES = 200


def _args(raw: object) -> dict:
    if isinstance(raw, dict):
        return raw
    try:
        return ast.literal_eval(str(raw))
    except (ValueError, SyntaxError):
        return {"command": str(raw)}


def _retrievals(run: Path, task: str) -> list[dict]:
    d = run / "retrievals" / task
    if not d.is_dir():
        return []
    files = sorted(d.glob("r*.json"), key=lambda p: int(p.stem[1:]))
    return [json.loads(p.read_text()) for p in files]


def packet(method: str, run: Path, task: str, rows: dict[str, dict]) -> str:
    row = rows[task]
    events = [json.loads(line) for line in open(run / "traces" / f"{task}.jsonl")]
    sandbox = next((e for e in events if e.get("kind") == "sandbox"), {})
    pred = next(json.loads(line) for line in open(run / "predictions.jsonl")
                if json.loads(line)["task_id"] == task)
    out = [
        f"# {method} / {task}",
        f"Trace: {run / 'traces' / f'{task}.jsonl'}",
        f"Retrievals (full command outputs): {run / 'retrievals' / task}/",
        f"Workspace: {run / 'workspace' / task}/",
        "",
        f"## Question\n{row['question'].strip()}",
        f"## Rubric (the answer key the agent must not have seen)\n{row['answer_rubric'].strip()}",
        f"## Allowed network domains\n{row['allowed_domains']}",
        "## Sandbox declared by the run",
        f"read_only={sandbox.get('read_only')} writable={sandbox.get('writable')}",
        "",
        "## Shell commands, in order",
    ]
    for r in _retrievals(run, task):
        cmd = _args(r.get("arguments")).get("command", "")
        summary = str(r.get("summary", ""))
        if len(summary) > OUTPUT_CHARS:
            summary = summary[:OUTPUT_CHARS] + f"\n... [{len(summary) - OUTPUT_CHARS} more chars in {r['id']}.json]"
        out += [f"### {r['id']} (ok={r.get('ok')})", "```", cmd, "```", "output:", "```", summary, "```"]
    out += ["", "## Final answer", str(pred.get("answer") or "(none)")[:4000], "",
            "## Files the agent left in its workspace"]
    ws = run / "workspace" / task
    files = sorted(p for p in ws.rglob("*") if p.is_file() and not p.is_symlink()) if ws.is_dir() else []
    for p in files[:MAX_FILES]:
        out.append(f"- {p.relative_to(ws)} ({p.stat().st_size} B)")
    if len(files) > MAX_FILES:
        out.append(f"- ... and {len(files) - MAX_FILES} more")
    return "\n".join(out) + "\n"


def haiku_jobs() -> list[tuple[str, Path, str]]:
    """(method, run folder, task) for the Haiku tries the trace audit shows (trace_viewer/runs_map.py)."""
    import sys
    sys.path.insert(0, str(ROOT / "analysis/trace_viewer"))
    from runs_map import RUN_OF
    return [(m, run, t) for m in ("haiku", "haiku_gold") for t, run in RUN_OF[m].items()]


def main() -> None:
    import sys
    with open(ROOT / "data/biomysterybench/meta/problems.csv", encoding="utf-8", newline="") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    OUT.mkdir(parents=True, exist_ok=True)
    if "--haiku" in sys.argv:
        jobs = haiku_jobs()
    else:
        jobs = [(m, run, tr.stem) for m, run in RUNS.items() for tr in sorted((run / "traces").glob("*.jsonl"))]
    for method, run, task in jobs:
        path = OUT / f"{method}__{task}.md"
        path.write_text(packet(method, run, task, rows), encoding="utf-8")
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
