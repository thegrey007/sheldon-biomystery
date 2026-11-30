"""Token counts of a Claude Code trial, from its stream-json transcript."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_claude_code.py"
spec = importlib.util.spec_from_file_location("run_claude_code", SCRIPT)
run_claude_code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_claude_code)


def assistant(message_id: str, output_tokens: int) -> dict:
    return {"type": "assistant", "message": {"model": "claude-sonnet-5-5", "id": message_id, "usage": {
        "input_tokens": 2, "output_tokens": output_tokens, "cache_read_input_tokens": 100,
        "cache_creation_input_tokens": 10}}}


def test_result_event_gives_totals_and_cost():
    events = [assistant("m1", 5), assistant("m1", 7), assistant("m2", 3), {"type": "result", "modelUsage": {
        "claude-sonnet-5-5": {"inputTokens": 4, "outputTokens": 10, "cacheReadInputTokens": 200,
                              "cacheCreationInputTokens": 20, "costUSD": 0.5}}}]
    usage, source = run_claude_code.token_usage(events)
    u = usage["claude-sonnet-5-5"]
    assert source == "result"
    assert (u.calls, u.output_tokens, u.cache_read_tokens, u.cost_usd) == (2, 10, 200, 0.5)


def test_stopped_run_sums_the_last_usage_of_each_response():
    usage, source = run_claude_code.token_usage([assistant("m1", 5), assistant("m1", 7), assistant("m2", 3)])
    u = usage["claude-sonnet-5-5"]
    assert source == "responses: output tokens a lower bound, cost unknown"
    assert (u.calls, u.input_tokens, u.output_tokens, u.cost_usd) == (2, 4, 10, 0.0)
