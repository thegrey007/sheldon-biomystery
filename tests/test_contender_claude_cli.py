"""The contender loop with atomic tests runs on the claude-cli engine: every tool step is one
CLI process (here a stand-in that returns no answer), and each stage then takes its answer from
the plain recovery call."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from sheldon.core import claude_cli
from sheldon.core.config import Config
from sheldon.core.llm import FakeLLM
from sheldon.core.types import Usage
from sheldon.runner import run_experiment
from sheldon.smoke import scripted, scripted_tools_for, write_synthetic_arc

CONTENDER_PARAMS = {
    "denoise": True, "reject": True, "contenders": True, "contender_kinds": 4,
    "contender_widen": "evidence", "expect_grades": True, "contender_set": True,
    "atomic_tests": True, "n_tests": 12, "contender_k": 8,
}


async def test_the_contender_loop_runs_on_the_claude_cli_engine(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("SHELDON_CLAUDE", "claude")
    monkeypatch.setenv("SHELDON_RUNS", str(tmp_path / "runs"))
    calls: list[list[str]] = []

    async def fake_run(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append(argv)
        return claude_cli.CliResult(
            text="", structured=None, usage=Usage(calls=1, cost_usd=0.01), model="claude-haiku-5-5",
            subtype="success", tools_offered=["mcp__harness__run_python", claude_cli_engine_tool()],
            mcp_status={"harness": "connected"}, num_turns=1)

    monkeypatch.setattr(claude_cli, "run", fake_run)
    write_synthetic_arc(tmp_path)
    cfg = Config(
        benchmark="arc-agi-1", method="sheldon", split="eval", engine="claude-cli",
        model="claude-haiku-5-5", effort=None, max_rounds=2, max_calls=None, max_usd=2.0,
        concurrency=1, cache=False, resume=False, tag="contender-cli",
        params={"mode": "staged", "max_regions": 2, "min_free_disk_gb": 0,
                "engine_params": {"max_steps": 200}, **CONTENDER_PARAMS,
                "benchmark_opts": {"root": str(tmp_path / "arc-agi-1"), "allow_code_exec": True}},
    )
    llm = FakeLLM(responder=scripted, tool_responder=scripted_tools_for(f"cli-{os.getpid()}"))
    summary = await run_experiment(cfg, llm=llm)
    assert summary["errors"] == 0 and summary["n"] == 3
    assert calls, "no stage ran through the CLI"
    for argv in calls:
        assert "--effort" not in argv
        assert argv[argv.index("--max-turns") + 1].isdigit()
        assert float(argv[argv.index("--max-budget-usd") + 1]) <= 2.0
    run = next((tmp_path / "runs").iterdir())
    assert list((run / "traces").glob("*.claude.*.jsonl")), "no CLI transcript kept beside the trace"


def claude_cli_engine_tool() -> str:
    from sheldon.engines.claude_cli.engine import STRUCTURED_OUTPUT_TOOL  # noqa: PLC0415

    return STRUCTURED_OUTPUT_TOOL


@pytest.mark.parametrize("effort", [None, "default"])
def test_no_effort_sends_no_effort_flag(effort):
    from sheldon.core.llm import cli_effort  # noqa: PLC0415

    assert cli_effort(effort) is None
    assert cli_effort("high") == "high"


def test_config_57_has_the_baseline_environment():
    root = Path(__file__).resolve().parents[1] / "configs/biomysterybench"
    cfg = Config.load(root / "57_atomic_tests_equal_haiku_cli.yaml")
    assert (cfg.engine, cfg.provider, cfg.model) == ("claude-cli", "claude-cli", "claude-haiku-5-5")
    assert cfg.effort is None and cfg.thinking and cfg.max_tokens == 16000
    assert cfg.max_rounds == 5 and cfg.concurrency == 2 and cfg.tag == "exp240" and cfg.max_seconds == 14400
    opts = cfg.params["benchmark_opts"]
    assert opts["isolate"] and opts["egress"] and opts["package_hosts"] and not opts.get("proxy")
    assert opts["judge_model"] == "claude-opus-5-5" and opts.get("judge_effort") is None
    assert "hb010" in opts["questions"] and opts["shell_timeout"] == 1800
    assert cfg.params["engine_params"] == {"max_steps": 200} and cfg.params["mode"] == "staged"
    assert cfg.params["atomic_tests"] and cfg.params["contender_odds"] == "equal"
    assert len(cfg.tasks.split(",")) == 22
