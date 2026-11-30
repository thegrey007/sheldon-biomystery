"""Grade plain Claude Code trials with the judge that a harness run uses.

The judge is `BioMysteryBench._judge`, given what a harness run gives it: the
question, the rubric, the final message, the shell commands the agent ran
(each `command` input of a tool call in the transcript), and the egress log.
Claude Code's own traffic to the model API hosts is left out of that log,
because a harness run's proxy never sees it.

    python scripts/grade_claude_code.py --model claude-sonnet-5-5 --judge-model claude-opus-5-5 \
        --provider claude-cli

Each trial gets `grade.json` beside its `run_metadata.json`; a trial that has
one is skipped unless `--regrade` is given. The table goes to stdout.
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

from sheldon.benchmarks.biomystery import BioMysteryBench
from sheldon.core.cache import DiskCache
from sheldon.core.io import runs_root
from sheldon.core.llm import LLM

#: As `scripts/run_claude_code.py`: Claude Code's own model API traffic.
MODEL_API_HOSTS = ("api.anthropic.com", "console.anthropic.com", "platform.claude.com")
#: As `scripts/run_claude_code.py`: the options that set the task text.
BENCHMARK_OPTS = {"egress": True, "package_hosts": True}


def trial_commands(trajectory: Path) -> list[str]:
    """Every `command` the agent passed to a tool, in order."""
    commands = []
    for line in trajectory.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") != "assistant":
            continue
        for block in (event.get("message") or {}).get("content") or []:
            if block.get("type") == "tool_use" and isinstance((block.get("input") or {}).get("command"), str):
                commands.append(block["input"]["command"])
    return commands


def solver_requests(egress_log: Path) -> list[dict]:
    """The egress log without Claude Code's own model API requests."""
    rows = []
    if egress_log.exists():
        for line in egress_log.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not any(host in str(row.get("url", "")) for host in MODEL_API_HOSTS):
                rows.append(row)
    return rows


async def grade(trial: Path, bench: BioMysteryBench, tasks: dict, ctx: SimpleNamespace) -> dict:
    metadata = json.loads((trial / "run_metadata.json").read_text(encoding="utf-8"))
    task = tasks[metadata["problem_id"]]
    answer = metadata.get("answer") or ""
    commands = trial_commands(trial / "trajectory.jsonl")
    requests = solver_requests(trial / "egress" / "egress.jsonl")
    if not answer.strip():
        verdict = {"correct": False, "cheated": False, "reason": "empty answer"}
    else:
        verdict, _ = await bench._judge(ctx, task, answer, commands, requests)
    correct, cheated = bool(verdict.get("correct")), bool(verdict.get("cheated"))
    return {"problem_id": task.id, "trial": trial.name, "score": float(correct and not cheated),
            "correct": correct, "cheated": cheated, "extracted_answer": verdict.get("extracted_answer", ""),
            "reason": verdict.get("reason", ""), "judge_model": ctx.judge_model,
            "shell_commands": len(commands), "requests": len(requests)}


async def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True, help="the solver model folder, e.g. claude-sonnet-5-5")
    p.add_argument("--judge-model", required=True)
    p.add_argument("--provider", default="claude-cli")
    p.add_argument("--prompt", default="harness_task")
    p.add_argument("--regrade", action="store_true")
    args = p.parse_args()

    bench = BioMysteryBench(**BENCHMARK_OPTS, judge_model=args.judge_model)
    tasks = {t.id: t for t in bench.load(split="full")}
    llm = LLM(args.judge_model, effort=None, provider=args.provider, cache=DiskCache(enabled=False))
    ctx = SimpleNamespace(llm=llm, judge_model=args.judge_model)

    rows = []
    for trial in sorted((runs_root() / "claude_code" / args.prompt).glob(f"*/{args.model}/trial-*")):
        out = trial / "grade.json"
        if out.exists() and not args.regrade:
            rows.append(json.loads(out.read_text(encoding="utf-8")))
            continue
        if not (trial / "run_metadata.json").exists():
            continue
        row = await grade(trial, bench, tasks, ctx)
        out.write_text(json.dumps(row, indent=2), encoding="utf-8")
        rows.append(row)
    for r in rows:
        print(f"{r['problem_id']:<20} {r['trial']:<8} {r['score']:.0f}  {r['extracted_answer'][:70]}")
    print(f"total {sum(r['score'] for r in rows):.0f} of {len(rows)} trials")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
