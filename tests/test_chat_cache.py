"""Claude on the OpenAI-compatible route (Haiku 5.5 as `system.ai.claude-haiku-5-5`
on the genie proxy): cache breakpoints, thinking off, prices, and routing only
that model there while the judge stays on the run's own backend."""

from __future__ import annotations

import logging
from types import SimpleNamespace

import pytest

from sheldon.core.config import Config
from sheldon.core.llm import LLM, OpenAIBackend, _mark_for_cache, estimate_cost
from sheldon.core.types import Usage

H55 = "system.ai.claude-haiku-5-5"


def _backend():
    return OpenAIBackend(base_url="http://proxy.invalid/v1", api_key="test")


def _req(model, **kw):
    return {"model": model, "max_tokens": 100, "system": "instructions",
            "messages": [{"role": "user", "content": "q"},
                         {"role": "assistant", "content": [{"type": "tool_use", "id": "t1", "name": "run_shell",
                                                            "input": {"cmd": "ls"}}]},
                         {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1",
                                                       "content": "file_a"}]}],
            **kw}


def test_the_system_prompt_and_the_newest_message_carry_the_breakpoints():
    msgs = _mark_for_cache([{"role": "system", "content": "sys"}, {"role": "user", "content": "q"},
                            {"role": "assistant", "content": None, "tool_calls": [{"id": "t1"}]},
                            {"role": "tool", "tool_call_id": "t1", "content": "out"}])
    assert msgs[0]["content"] == [{"type": "text", "text": "sys", "cache_control": {"type": "ephemeral"}}]
    assert msgs[1]["content"] == "q"  # untouched: only two breakpoints
    assert msgs[3]["content"][-1]["cache_control"] == {"type": "ephemeral"}
    assert msgs[3]["tool_call_id"] == "t1"


def test_claude_on_the_chat_route_is_marked_and_does_not_think():
    p = _backend()._params(_req(H55, cache_control={"type": "ephemeral"}), None)
    assert p["extra_body"] == {"thinking": {"type": "disabled"}}
    assert p["messages"][0]["content"][-1]["cache_control"] == {"type": "ephemeral"}
    assert p["messages"][-1]["role"] == "tool" and p["messages"][-1]["content"][-1]["text"] == "file_a"
    # no caching asked for: thinking still off, nothing marked
    q = _backend()._params(_req(H55), None)
    assert q["extra_body"] and isinstance(q["messages"][0]["content"], str)


def test_other_models_on_the_chat_route_are_left_alone():
    p = _backend()._params(_req("gpt-5.6-terra", cache_control={"type": "ephemeral"}), None)
    assert "extra_body" not in p and isinstance(p["messages"][0]["content"], str)


def test_haiku_55_prices_by_prompt_length():
    short = Usage(input_tokens=50_000, output_tokens=1_000)
    assert estimate_cost(H55, short) == pytest.approx((50_000 * 0.10 + 1_000 * 0.50) / 1e6)
    long = Usage(input_tokens=20_000, cache_read_tokens=90_000, output_tokens=1_000)
    assert estimate_cost(H55, long) == pytest.approx((20_000 * 0.50 + 90_000 * 0.05 + 1_000 * 2.50) / 1e6)


def test_usage_reads_cache_writes_and_prices_by_the_model_asked_for():
    resp = SimpleNamespace(model="databricks-claude-haiku-5-5", usage=SimpleNamespace(
        prompt_tokens=20_000, completion_tokens=500, cache_creation_input_tokens=6_000,
        prompt_tokens_details=SimpleNamespace(cached_tokens=13_000)))
    u = OpenAIBackend._usage(resp, None, H55)
    assert (u.input_tokens, u.cache_read_tokens, u.cache_write_tokens) == (1_000, 13_000, 6_000)
    assert u.cost_usd == pytest.approx(estimate_cost(H55, u))


def test_a_run_of_uncached_marked_calls_is_warned_about_once(caplog):
    b = _backend()
    with caplog.at_level(logging.WARNING):
        for _ in range(5):
            b._watch_cache(H55, Usage(input_tokens=20_000))
    assert sum("prompt caching is not applying" in r.message for r in caplog.records) == 1
    ok = _backend()
    ok._watch_cache(H55, Usage(input_tokens=100, cache_read_tokens=20_000))
    for _ in range(5):
        ok._watch_cache(H55, Usage(input_tokens=20_000))
    assert not ok._cache_watch["warned"]


def test_only_the_listed_models_go_to_the_chat_route(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    llm = LLM(model=H55, provider="anthropic", base_url="http://proxy.invalid/v1", chat_models=["system.ai.*"])
    assert llm._backend_for(H55).name == "openai"
    assert llm._backend_for("claude-opus-5.5").name == "anthropic"  # the judge
    assert LLM(model=H55, provider="anthropic")._backend_for(H55).name == "anthropic"


def test_chat_models_unset_leaves_every_run_id_alone():
    base = Config()
    assert "chat_models" not in str(base.config_hash) and base.config_hash == Config(chat_models=[]).config_hash
    assert Config(chat_models=["system.ai.*"]).config_hash != base.config_hash


def test_the_json_fallback_hint_is_added_as_a_part_to_a_marked_message():
    from pydantic import BaseModel

    from sheldon.core.llm import _append_schema_hint

    class Out(BaseModel):
        x: int = 0

    marked = _mark_for_cache([{"role": "user", "content": "q"}])[-1]
    hinted = _append_schema_hint(marked, Out)
    assert hinted["content"][0] == {"type": "text", "text": "q", "cache_control": {"type": "ephemeral"}}
    assert hinted["content"][-1]["text"].startswith("Your reply must be a single JSON object")
    assert _append_schema_hint({"role": "user", "content": "q"}, Out)["content"].startswith("q\n\nYour reply")


def test_a_rate_limit_body_is_transient_whatever_its_status():
    from sheldon.core.llm import _transient

    class APIStatusError(Exception):
        status_code = 400

    msg = ("{'type': 'error', 'error': {'type': 'rate_limit_error', 'message': "
           "'REQUEST_LIMIT_EXCEEDED: Exceeded workspace input tokens per minute rate limit'}}")
    assert _transient(APIStatusError(msg))
    assert not _transient(APIStatusError("invalid_request_error: bad schema"))
