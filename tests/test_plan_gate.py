"""The plan gate: the readings of the CLI stream, their merge in the shared state file, the gate that closes only
at the plan limit, the reset time, and the CLI session that goes on after the reset."""

from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone

import pytest

from sheldon.core import claude_cli, plan_gate
from sheldon.core.types import Usage


def reading(utilization: float, resets_at: float, status: str = "allowed") -> dict:
    return {"type": "rate_limit_event", "rate_limit_info": {
        "status": status, "resetsAt": resets_at, "rateLimitType": "five_hour",
        "unifiedWindows": {"five_hour": {"utilization": utilization, "resetsAt": resets_at, "status": status}}}}


def stream(*events: dict) -> str:
    return "\n".join(json.dumps(e) for e in events)


RESULT = {"type": "result", "subtype": "success", "is_error": False, "result": "done", "usage": {}}
LIMIT_TEXT = "You've hit your 5-hour limit · resets 11:30pm (UTC)"


def limited(*events: dict, turns: int = 4) -> claude_cli.CliResult:
    end = {"type": "result", "subtype": "success", "is_error": True, "result": LIMIT_TEXT, "num_turns": turns,
           "total_cost_usd": 0.25, "usage": {"output_tokens": 100}}
    return claude_cli.parse_stream(stream(*events, end), 0, "")


@pytest.fixture
def gate(monkeypatch, tmp_path):
    path = tmp_path / "plan_state.json"
    monkeypatch.setenv("SHELDON_PLAN_STATE", str(path))
    monkeypatch.setenv("SHELDON_CLAUDE", "claude")
    return path


def test_the_stream_gives_the_largest_reading_of_the_window():
    later = time.time() + 3600
    res = claude_cli.parse_stream(stream(reading(0.40, later), reading(0.45, later), RESULT), 0, "")
    assert res.plan_windows == {"five_hour": {"utilization": 0.45, "status": "allowed", "resets_at": later}}
    assert res.text == "done"


def test_a_later_reset_is_a_new_window_and_an_earlier_one_is_ignored():
    now = time.time()
    old = {"five_hour": {"utilization": 0.9, "status": "rejected", "resets_at": now}}
    new = {"five_hour": {"utilization": 0.05, "status": "allowed", "resets_at": now + 5 * 3600}}
    assert plan_gate.merge(old, new) == new
    assert plan_gate.merge(new, old) == new


def test_the_gate_closes_only_at_a_full_or_stopped_window_until_the_reset():
    now = 1000.0
    warning = {"five_hour": {"utilization": 0.99, "status": "allowed_warning", "resets_at": now + 100}}
    full = {"five_hour": {"utilization": 1.0, "status": "allowed", "resets_at": now + 100}}
    stopped = {"five_hour": {"utilization": 0.10, "status": "rejected", "resets_at": now + 100}}
    reset = {"five_hour": {"utilization": 1.0, "status": "rejected",
                           "resets_at": now - plan_gate.RESET_MARGIN_SECONDS}}
    assert plan_gate.closed_until(warning, now) is None
    assert plan_gate.closed_until(full, now) == now + 100
    assert plan_gate.closed_until(stopped, now) == now + 100
    assert plan_gate.closed_until(reset, now) is None


def test_the_limit_text_gives_the_next_reset_time():
    now = datetime(2026, 11, 19, 17, 0, tzinfo=timezone.utc).timestamp()
    assert plan_gate.reset_from_text(LIMIT_TEXT, now) == datetime(2026, 11, 19, 23, 30, tzinfo=timezone.utc).timestamp()
    late = datetime(2026, 11, 19, 23, 45, tzinfo=timezone.utc).timestamp()
    assert plan_gate.reset_from_text(LIMIT_TEXT, late) == datetime(2026, 11, 20, 23, 30, tzinfo=timezone.utc).timestamp()
    dated = "You've hit your weekly limit · resets Nov 24, 5am (UTC)"
    assert plan_gate.reset_from_text(dated, now) == datetime(2026, 11, 24, 5, 0, tzinfo=timezone.utc).timestamp()
    assert plan_gate.reset_from_text("no time here", now) is None


def test_the_reset_of_a_limit_comes_from_the_reading_before_the_text(gate):
    resets = time.time() + 1800
    res = limited(reading(1.0, resets, "rejected"))
    assert plan_gate.reset_of_limit(res.plan_windows, res.text, time.time()) == resets
    assert plan_gate.reset_of_limit({}, LIMIT_TEXT, time.time()) == plan_gate.reset_from_text(LIMIT_TEXT, time.time())


def test_with_no_state_file_the_gate_does_nothing(monkeypatch):
    monkeypatch.delenv("SHELDON_PLAN_STATE", raising=False)
    plan_gate.record({"five_hour": {"utilization": 1.0, "status": "rejected", "resets_at": time.time() + 60}})
    assert asyncio.run(plan_gate.wait_until_open()) == 0.0


def test_resume_argv_keeps_the_session_and_takes_off_what_was_spent():
    argv = ["claude", "-p", "--no-session-persistence", "--max-turns", "40", "--max-budget-usd", "1.0000"]
    used = claude_cli.CliResult(text="", num_turns=12, usage=Usage(cost_usd=0.25))
    assert claude_cli.session_argv(argv, "s1") == ["claude", "-p", "--max-turns", "40", "--max-budget-usd",
                                                   "1.0000", "--session-id", "s1"]
    assert claude_cli.resume_argv(argv, "s1", used) == ["claude", "-p", "--max-turns", "28", "--max-budget-usd",
                                                        "0.7500", "--resume", "s1"]


def test_a_session_that_reached_the_limit_goes_on_after_the_reset(gate, monkeypatch, tmp_path):
    resets = time.time() + 1800
    config = tmp_path / "config"
    calls, closed_at_sleep = [], []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append((argv, prompt))
        session = argv[argv.index("--session-id") + 1] if "--session-id" in argv else None
        if session:
            (config / "projects" / "w").mkdir(parents=True, exist_ok=True)
            (config / "projects" / "w" / f"{session}.jsonl").write_text("{}")
            return limited(reading(1.0, resets, "rejected"))
        return claude_cli.parse_stream(stream({"type": "result", "subtype": "success", "is_error": False,
                                               "result": "done", "num_turns": 3, "total_cost_usd": 0.5,
                                               "usage": {"output_tokens": 50}}), 0, "")

    async def fake_sleep(seconds):
        closed_at_sleep.append(plan_gate.closed_until(plan_gate.load(gate), time.time()))
        plan_gate.record({"five_hour": {"utilization": 0.0, "status": "allowed", "resets_at": resets + 5 * 3600}})

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    monkeypatch.setattr(claude_cli.asyncio, "sleep", fake_sleep)
    argv = ["claude", "-p", "--no-session-persistence", "--max-turns", "40"]
    res = asyncio.run(claude_cli.run(argv, "task", cwd=".", env={"CLAUDE_CONFIG_DIR": str(config)},
                                     timeout_seconds=1))
    (first_argv, first_prompt), (second_argv, second_prompt) = calls
    session = first_argv[first_argv.index("--session-id") + 1]
    assert first_prompt == "task" and "--no-session-persistence" not in first_argv
    assert second_prompt == claude_cli.CONTINUE_PROMPT and second_argv[-2:] == ["--resume", session]
    assert second_argv[second_argv.index("--max-turns") + 1] == "36"
    assert closed_at_sleep == [resets]
    assert res.text == "done" and not res.is_error and res.num_turns == 7
    assert res.usage.output_tokens == 150 and abs(res.usage.cost_usd - 0.75) < 1e-9
    assert not list(config.glob("projects/*/*.jsonl"))


def test_with_no_reset_time_a_probe_reads_it(gate, monkeypatch):
    resets = time.time() + 900
    no_time = claude_cli.CliResult(text="You've hit your limit", is_error=True, subtype="success")
    probe_reply = limited(reading(1.0, resets, "rejected"))
    calls = []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append(prompt)
        if prompt == "Reply with OK.":
            return probe_reply
        return no_time if len(calls) == 1 else claude_cli.CliResult(text="done")

    async def fake_sleep(seconds):
        plan_gate.record({"five_hour": {"utilization": 0.0, "status": "allowed", "resets_at": resets + 5 * 3600}})

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    monkeypatch.setattr(claude_cli.asyncio, "sleep", fake_sleep)
    res = asyncio.run(claude_cli.run(["claude", "--model", "m"], "task", cwd=".", env={}, timeout_seconds=1))
    assert calls == ["task", "Reply with OK.", claude_cli.CONTINUE_PROMPT] and res.text == "done"


def test_the_repeats_after_the_limit_are_bounded(gate, monkeypatch):
    calls = []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append(prompt)
        return limited(reading(1.0, time.time() + 600, "rejected"))

    async def fake_sleep(seconds):
        plan_gate._write(gate, {})

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    monkeypatch.setattr(claude_cli.asyncio, "sleep", fake_sleep)
    res = asyncio.run(claude_cli.run(["claude"], "p", cwd=".", env={}, timeout_seconds=1))
    assert claude_cli.is_plan_limit(res) and len(calls) == 1 + claude_cli.PLAN_LIMIT_REPEATS


def test_without_the_gate_a_plan_limit_stop_is_returned_and_the_argv_is_unchanged(monkeypatch):
    monkeypatch.delenv("SHELDON_PLAN_STATE", raising=False)
    limit = claude_cli.CliResult(text="You've hit your limit", is_error=True, subtype="success")
    calls = []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append(argv)
        return limit

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    argv = ["claude", "--no-session-persistence"]
    res = asyncio.run(claude_cli.run(argv, "p", cwd=".", env={}, timeout_seconds=1))
    assert res is limit and calls == [argv]
