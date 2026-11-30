#!/usr/bin/env python3
"""Check a config's per-task telemetry stacks before a run, with no model call.

    scripts/orca_stack_check.py -c <config.yaml> --restore
        restore every snapshot the config's tasks need into the restored-data
        store, so no task of the run waits on a restore

    scripts/orca_stack_check.py -c <config.yaml> --task <id>
        bring that task's stack up, ask each of the four services what an
        agent would first ask it, and take the stack down again

Reads the benchmark's options from the config, so it exercises the same
backend, paths and ports the run will.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sheldon.benchmarks import get as get_benchmark  # noqa: E402
from sheldon.core.config import Config  # noqa: E402


def curl(url: str, *args: str) -> str:
    return subprocess.run(["curl", "-s", "-m", "30", *args, url],  # noqa: S603, S607
                          capture_output=True, text=True, check=False).stdout


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-c", "--config", required=True)
    ap.add_argument("--restore", action="store_true", help="restore the tasks' snapshots")
    ap.add_argument("--task", default=None, help="bring this task's stack up and query it")
    args = ap.parse_args()
    if not args.restore and not args.task:
        ap.error("give --restore, --task, or both")

    cfg = Config.load(args.config)
    bench = get_benchmark(cfg.benchmark, **cfg.params.get("benchmark_opts", {}))
    if not bench.opts.get("per_task_stack"):
        raise SystemExit(f"{args.config} does not set benchmark_opts.per_task_stack")
    problems = bench.check()
    if problems:
        raise SystemExit("\n".join(problems))
    # Loading the tasks renders their instructions, which name a report path
    # under the run directory; this check has no run, so a throwaway one.
    bench.bind_run(Path(tempfile.mkdtemp(prefix="orca-stack-check-")))
    tasks = {t.id: t for t in bench.load(cfg.split, limit=None, seed=cfg.seed)}
    wanted = [t.strip() for t in cfg.tasks.split(",") if t.strip()] or list(tasks)
    missing = [t for t in wanted if t not in tasks]
    if missing:
        raise SystemExit(f"no such task(s) in {cfg.split}: {missing}")
    stacks = bench._stack_manager()  # noqa: SLF001

    if args.restore:
        snapshots = sorted({str(tasks[t].meta["snapshot_name"]) for t in wanted})
        print(f"{len(snapshots)} snapshot(s) for {len(wanted)} task(s)")

        async def one(name: str) -> None:
            t0 = time.time()
            restored = await stacks.restore(name)
            print(f"  {name}: {restored} ({time.time() - t0:.0f}s)")

        await asyncio.gather(*(one(s) for s in snapshots))

    if args.task:
        if args.task not in tasks:
            raise SystemExit(f"no such task in {cfg.split}: {args.task}")
        task = tasks[args.task].blind()
        t0 = time.time()
        await bench.prepare(task)
        try:
            env = bench._shell_env(task.id)  # noqa: SLF001
            print(f"up in {time.time() - t0:.0f}s: {env}")
            auth = ("-u", "admin:admin")
            sources = json.loads(curl(f"{env['GRAFANA_URL']}/api/datasources", *auth))
            print("grafana datasources:", [(d["name"], d["type"]) for d in sources])
            names = json.loads(curl(f"{env['PROMETHEUS_URL']}/api/v1/label/__name__/values"))
            print("prometheus metric names:", len(names.get("data", [])))
            print("opensearch indices:")
            print(curl(f"{env['OPENSEARCH_URL']}/_cat/indices?h=index,docs.count&s=index").rstrip())
            repositories = json.loads(curl(f"{env['OPENSEARCH_URL']}/_snapshot/_all"))
            print("opensearch snapshot repositories (must be none):", repositories)
            services = json.loads(curl(f"{env['JAEGER_URL']}/api/services"))
            print("jaeger services:", len(services.get("data") or []))
            if repositories:
                raise SystemExit("the task's OpenSearch has a snapshot repository registered")
        finally:
            await bench.release(task)
            print("down")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
