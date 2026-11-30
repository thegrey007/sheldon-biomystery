"""The openai-responses provider translates an Anthropic-shaped request into the Responses API."""

from __future__ import annotations

from types import SimpleNamespace

from pydantic import BaseModel

from sheldon.core.llm import LLM, OpenAIResponsesBackend, make_backend

TOOL = {"name": "run_shell", "description": "Run a command.",
        "input_schema": {"type": "object", "properties": {"command": {"type": "string"}}}}


def backend() -> OpenAIResponsesBackend:
    return OpenAIResponsesBackend(base_url="http://127.0.0.1:9/v1", api_key="test")


def test_make_backend_knows_the_provider():
    assert isinstance(make_backend("openai-responses", "http://127.0.0.1:9/v1", "test"), OpenAIResponsesBackend)


def test_tool_loop_turns_become_response_items():
    reasoning = {"type": "reasoning", "id": "rs_1", "encrypted_content": "abc", "summary": []}
    req = {
        "model": "gpt-5.6-luna", "max_tokens": 1000, "system": "Be brief.",
        "output_config": {"effort": "high"}, "tools": [TOOL],
        "messages": [
            {"role": "user", "content": "List the files."},
            {"role": "assistant", "content": [
                {"type": "reasoning", "item": reasoning},
                {"type": "tool_use", "id": "call_1", "name": "run_shell", "input": {"command": "ls"}},
            ]},
            {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": "call_1", "content": [{"type": "text", "text": "a.txt"}]},
            ]},
        ],
    }
    params = backend()._params(req, None)
    assert params["instructions"] == "Be brief."
    assert params["reasoning"] == {"effort": "high"}
    assert params["max_output_tokens"] == 1000 and params["store"] is False
    assert params["tools"][0]["type"] == "function" and params["tools"][0]["name"] == "run_shell"
    assert params["input"] == [
        {"role": "user", "content": "List the files."},
        reasoning,
        {"type": "function_call", "call_id": "call_1", "name": "run_shell", "arguments": '{"command": "ls"}'},
        {"type": "function_call_output", "call_id": "call_1", "output": "a.txt"},
    ]


class Answer(BaseModel):
    value: str


def test_schema_becomes_a_json_schema_format():
    req = {"model": "gpt-5.6-luna", "max_tokens": 10, "messages": [{"role": "user", "content": "x"}]}
    fmt = backend()._params(req, Answer)["text"]["format"]
    assert fmt["type"] == "json_schema" and fmt["name"] == "Answer"


async def test_reply_items_become_content_blocks():
    reply = SimpleNamespace(
        status="completed", model="gpt-5.6-luna",
        usage=SimpleNamespace(input_tokens=100, output_tokens=20,
                              input_tokens_details=SimpleNamespace(cached_tokens=40), cost=0.01),
        output=[
            SimpleNamespace(type="reasoning", model_dump=lambda **_k: {"type": "reasoning", "id": "rs_2"}),
            SimpleNamespace(type="function_call", call_id="call_2", name="run_shell", arguments='{"command": "pwd"}'),
        ],
    )
    b = backend()

    async def create(**_params):
        return reply

    b.client = SimpleNamespace(responses=SimpleNamespace(create=create))
    req = {"model": "gpt-5.6-luna", "max_tokens": 10, "messages": [{"role": "user", "content": "x"}]}
    res = await b.call(req, None)
    assert res.stop_reason == "tool_use"
    assert res.content == [
        {"type": "reasoning", "item": {"type": "reasoning", "id": "rs_2"}},
        {"type": "tool_use", "id": "call_2", "name": "run_shell", "input": {"command": "pwd"}},
    ]
    assert (res.usage.input_tokens, res.usage.cache_read_tokens, res.usage.cost_usd) == (60, 40, 0.01)


def test_effort_goes_out_for_every_model():
    llm = LLM(provider="openai-responses", base_url="http://127.0.0.1:9/v1", api_key="test")
    req = llm._request("x", None, "gpt-5.6-luna", "high", 10, False, False)
    assert req["output_config"] == {"effort": "high"}


def test_unknown_served_name_is_priced_as_the_requested_model():
    reply = SimpleNamespace(model="gpt-5.6-luna-2026-10-01",
                            usage=SimpleNamespace(input_tokens=1_000_000, output_tokens=0))
    assert OpenAIResponsesBackend._usage(reply, "gpt-5.6-luna").cost_usd == 1.00
