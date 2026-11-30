"""Run stock Claude Code on one BioMysteryBench problem inside docker/biomystery/.

Claude Code gets the task text of the harness's `direct` method: the BMB
statement (question, data listing, rules, network note) and the answer format,
built by `sheldon.benchmarks.biomystery` with the options of the direct baseline. Its own
system prompt and tools stay as they are, except WebSearch and WebFetch, which
would reach the web outside the egress proxy. The answer is Claude Code's final
message, as in `direct`.

Claude Code runs in the same sandbox as the harness's shell (`sheldon.core.isolation`):
the system read-only, the problem's data read-only, its work folder and its config
folder writable, and no network but the task's egress proxy. The proxy lets through
the problem's allowed hosts, the package hosts, and the model API hosts that Claude
Code itself needs; a request body to a model API host is not logged.

Run through docker/biomystery/run_claude_code.sh (or .ps1), which passes the login: the token
CLAUDE_CODE_OAUTH_TOKEN when set, else the Claude Code config folder mounted at /claude-config:

    python scripts/run_claude_code.py hb012 --model claude-sonnet-5-5

Each trial goes to runs/claude_code/harness_task/<problem>/<model>/trial-<n>/:
  workdir/             the folder Claude Code starts in, with links to the problem's files
  prompt.txt           what Claude Code is given on stdin
  trajectory.jsonl     the stream-json transcript
  stderr.txt           Claude Code's stderr
  egress/              the proxy's allowed hosts and its log of every request
  run_metadata.json    versions, flags, times, exit code, answer, tokens, cost and network summary

Each trial's tokens and Claude Code's cost estimate go to the spend ledger
(`sheldon spend`) under the account `claude-subscription`.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from sheldon.benchmarks.biomystery import BioMysteryBench
from sheldon.core.egress import TaskEgress, proxy_environment
from sheldon.core.io import runs_root
from sheldon.core.isolation import Sandbox
from sheldon.core.spend import record_spend
from sheldon.core.types import Task, Usage

#: Claude Code's own traffic with a subscription login: the Messages API and the
#: sign-in hosts that refresh the token.
MODEL_API_HOSTS = ("api.anthropic.com", "console.anthropic.com", "platform.claude.com")
#: The proxy's CA, which Node does not read from the system store.
EGRESS_CA_CERT = "/usr/local/share/ca-certificates/sheldon-egress.crt"
#: The ledger's name for the Claude Code login, which has no API key to fingerprint.
SUBSCRIPTION_ACCOUNT = "claude-subscription"
TOOL_PATH = "/usr/local/bio/bin:/usr/local/bin:/usr/bin:/bin"
#: The benchmark options of the harness's direct baseline (configs/sheldon_bmb_experiments/base.yaml),
#: so that the task text matches it. Its hb010 question replacement is left out.
BENCHMARK_OPTS = {"egress": True, "package_hosts": True}
PROMPT_NAME = "harness_task"


def harness_task(problem_id: str) -> tuple[BioMysteryBench, Task]:
    bench = BioMysteryBench(**BENCHMARK_OPTS)
    for task in bench.load(split="full"):
        if task.id == problem_id:
            return bench, task
    raise SystemExit(f"{problem_id} is not in {bench.root / 'meta' / 'problems.csv'}")


def next_trial_dir(base: Path) -> Path:
    n = 1
    while (base / f"trial-{n}").exists():
        n += 1
    return base / f"trial-{n}"


def claude_flags(model: str) -> list[str]:
    return ["-p", "--output-format", "stream-json", "--verbose", "--model", model,
            "--permission-mode", "bypassPermissions", "--disallowedTools", "WebSearch,WebFetch",
            "--strict-mcp-config"]


def sandbox_env(config_dir: Path, workdir: Path) -> dict[str, str]:
    return {
        **proxy_environment(),
        "NODE_EXTRA_CA_CERTS": EGRESS_CA_CERT,
        "PATH": TOOL_PATH,
        "SHELL": "/bin/bash",
        "SHELDON_WORKSPACE": str(workdir),
        "CLAUDE_CONFIG_DIR": str(config_dir),
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "DISABLE_AUTOUPDATER": "1",
        "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1",
        "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
        # bypassPermissions refuses to start as root outside a sandbox.
        "IS_SANDBOX": "1",
        # The login when it is a token (`claude setup-token`) and not a folder.
        **({"CLAUDE_CODE_OAUTH_TOKEN": token} if (token := os.environ.get("CLAUDE_CODE_OAUTH_TOKEN")) else {}),
    }


def trajectory_events(trajectory: Path) -> list[dict]:
    events = []
    if trajectory.exists():
        for line in trajectory.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def token_usage(events: list[dict]) -> tuple[dict[str, Usage], str]:
    """Tokens and cost for each model, and where they came from.

    Claude Code's closing `result` event holds the totals and its own cost
    estimate at list prices. A run stopped by the timeout has no such event;
    then the tokens are summed from each API response (the last usage seen for
    each message id). That usage is the one sent when the response starts, so
    its input and cache counts are exact and its output count is a lower
    bound. The cost is unknown, left at 0."""
    calls: dict[str, set[str]] = defaultdict(set)
    last_usage: dict[tuple[str, str], dict] = {}
    for event in events:
        message = event.get("message") or {}
        if event.get("type") == "assistant" and message.get("model"):
            calls[message["model"]].add(message.get("id", ""))
            last_usage[(message["model"], message.get("id", ""))] = message.get("usage") or {}
    result = next((e for e in reversed(events) if e.get("type") == "result"), None)
    if result and result.get("modelUsage"):
        return {model: Usage(calls=len(calls.get(model, ())), input_tokens=u.get("inputTokens", 0),
                             output_tokens=u.get("outputTokens", 0),
                             cache_read_tokens=u.get("cacheReadInputTokens", 0),
                             cache_write_tokens=u.get("cacheCreationInputTokens", 0),
                             cost_usd=float(u.get("costUSD") or 0))
                for model, u in result["modelUsage"].items()}, "result"
    usage: dict[str, Usage] = defaultdict(Usage)
    for (model, _), u in last_usage.items():
        usage[model] += Usage(calls=1, input_tokens=u.get("input_tokens", 0),
                              output_tokens=u.get("output_tokens", 0),
                              cache_read_tokens=u.get("cache_read_input_tokens", 0),
                              cache_write_tokens=u.get("cache_creation_input_tokens", 0))
    return dict(usage), "responses: output tokens a lower bound, cost unknown"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("problem_id")
    p.add_argument("--model", required=True)
    p.add_argument("--config-dir", default="/claude-config", type=Path)
    p.add_argument("--timeout-seconds", type=float, default=3600)
    args = p.parse_args()

    bench, task = harness_task(args.problem_id)
    data_dir = bench.problem_dir(task.id)
    if not data_dir.is_dir():
        raise SystemExit(f"no data for {task.id} in {data_dir}")
    if os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        args.config_dir.mkdir(parents=True, exist_ok=True)
    elif not (args.config_dir / ".credentials.json").exists():
        raise SystemExit(f"no Claude Code login in {args.config_dir}; mount the config folder there "
                         "or set CLAUDE_CODE_OAUTH_TOKEN")
    claude = shutil.which("claude")
    if claude is None:
        raise SystemExit("`claude` is not installed; build docker/biomystery/claude-code.Dockerfile")

    trial_dir = next_trial_dir(runs_root() / "claude_code" / PROMPT_NAME / task.id / args.model)
    workdir = trial_dir / "workdir"
    workdir.mkdir(parents=True)
    bench.workspace(task, workdir)
    prompt_path = trial_dir / "prompt.txt"
    prompt_path.write_text(f"{task.question}\n\n{bench.answer_format}", encoding="utf-8")

    allowed = list(dict.fromkeys([*bench.allowed_hosts(task.payload["allowed_domains"]), *MODEL_API_HOSTS]))
    flags = claude_flags(args.model)
    version = subprocess.run([claude, "--version"], capture_output=True, text=True).stdout.strip()
    started = datetime.now(UTC)
    t0 = time.monotonic()
    timed_out = False
    with TaskEgress(allowed, trial_dir / "egress", body_unlogged_hosts=list(MODEL_API_HOSTS)) as egress:
        sandbox = Sandbox.of(read_only=[data_dir], writable=[workdir, args.config_dir],
                             env=sandbox_env(args.config_dir, workdir), egress_socket=egress.socket)
        argv = sandbox.wrap([claude, *flags], chdir=workdir)
        with open(prompt_path, "rb") as stdin, open(trial_dir / "trajectory.jsonl", "wb") as stdout, \
                open(trial_dir / "stderr.txt", "wb") as stderr:
            try:
                exit_code = subprocess.run(argv, stdin=stdin, stdout=stdout, stderr=stderr,
                                           timeout=args.timeout_seconds).returncode
            except subprocess.TimeoutExpired:
                exit_code, timed_out = None, True
        requests = egress.requests()
    wall_seconds = round(time.monotonic() - t0, 1)

    events = trajectory_events(trial_dir / "trajectory.jsonl")
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    answer = result.get("result")
    usage, usage_source = token_usage(events)
    for model, u in usage.items():
        record_spend(model=model, usage=u, tag="claude_code", api_key=None, base_url="https://api.anthropic.com",
                     task_id=task.id, source=f"claude_code:{trial_dir.relative_to(runs_root())}",
                     account=SUBSCRIPTION_ACCOUNT)
    refused_hosts = sorted({r["url"] for r in requests if r.get("decision") == "refused"})
    metadata = {
        "problem_id": task.id, "prompt": PROMPT_NAME, "trial_dir": str(trial_dir), "model_requested": args.model,
        "claude_code_version": version, "claude_flags": flags, "allowed_hosts": allowed,
        "human_solvable": task.meta["human_solvable"], "start_utc": started.isoformat(timespec="seconds"),
        "wall_seconds": wall_seconds, "timed_out": timed_out, "claude_exit_code": exit_code,
        "answer": answer, "num_turns": result.get("num_turns"), "is_error": result.get("is_error"),
        "total_cost_usd": result.get("total_cost_usd"), "models_used": sorted(usage),
        "token_usage": {model: u.to_dict() for model, u in usage.items()}, "token_usage_source": usage_source,
        "requests_allowed": sum(r.get("decision") == "allowed" for r in requests),
        "requests_refused": len([r for r in requests if r.get("decision") == "refused"]),
        "refused_urls": refused_hosts,
    }
    (trial_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps({k: metadata[k] for k in ("trial_dir", "wall_seconds", "claude_exit_code", "timed_out",
                                                "answer", "num_turns", "total_cost_usd", "token_usage",
                                                "requests_allowed", "requests_refused", "refused_urls")}, indent=2))
    print(f"rubric: {task.answer['rubric']}")
    return 0 if exit_code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
