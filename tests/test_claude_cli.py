"""The Claude Code CLI route: its command line, its child environment, its
stream-json parse, and the claude-cli engine's refusal of built-in tools."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

import pytest

from sheldon.core import claude_cli
from sheldon.core.llm import ClaudeCliBackend
from sheldon.engines.claude_cli import engine as cli_engine


@pytest.fixture(autouse=True)
def fixed_executable(monkeypatch):
    monkeypatch.setenv("SHELDON_CLAUDE", "claude")


def stream(*events: dict) -> str:
    return "\n".join(json.dumps(e) for e in events)


def init(tools: list[str]) -> dict:
    return {"type": "system", "subtype": "init", "model": "claude-sonnet-5-5", "tools": tools}


def result(**kw) -> dict:
    return {"type": "result", "subtype": "success", "is_error": False, "result": "answer", "num_turns": 3,
            "total_cost_usd": 0.25, "usage": {"input_tokens": 10, "output_tokens": 20,
                                              "cache_read_input_tokens": 30, "cache_creation_input_tokens": 40},
            **kw}


def test_base_argv_turns_off_tools_settings_and_sessions():
    argv = claude_cli.base_argv("claude-sonnet-5-5", None)
    assert argv[argv.index("--tools") + 1] == ""
    assert argv[argv.index("--setting-sources") + 1] == ""
    assert {"--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"} <= set(argv)
    assert "--effort" not in argv
    assert claude_cli.base_argv("m", "high")[-2:] == ["--effort", "high"]


def test_environment_keeps_only_the_login(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "t")
    monkeypatch.setenv("SHELDON_CLAUDE_CONFIG_DIR", "/claude-config")
    env = claude_cli.environment({"MAX_MCP_OUTPUT_TOKENS": "40000"})
    assert "ANTHROPIC_API_KEY" not in env and "CLAUDECODE" not in env
    assert env["CLAUDE_CODE_OAUTH_TOKEN"] == "t"
    assert env["CLAUDE_CONFIG_DIR"] == "/claude-config"
    assert env["CLAUDE_CODE_DISABLE_CLAUDE_MDS"] == "1"
    assert env["MAX_MCP_OUTPUT_TOKENS"] == "40000"


def test_parse_stream_reads_result_tools_and_calls():
    message = {"type": "assistant", "message": {"id": "m1", "content": [
        {"type": "tool_use", "name": "mcp__harness__run_shell"}]}}
    res = claude_cli.parse_stream(stream(init(["mcp__harness__run_shell"]), message,
                                         {"type": "assistant", "message": {"id": "m1", "content": []}},
                                         {"type": "assistant", "message": {"id": "m2", "content": []}},
                                         result()), 0, "")
    assert (res.text, res.num_turns, res.model) == ("answer", 3, "claude-sonnet-5-5")
    assert res.tools_offered == ["mcp__harness__run_shell"]
    assert res.tool_uses == ["mcp__harness__run_shell"]
    assert (res.usage.calls, res.usage.output_tokens, res.usage.cache_write_tokens) == (2, 20, 40)
    assert res.usage.cost_usd == 0.25


def test_parse_stream_without_result_is_an_error():
    res = claude_cli.parse_stream("not json\n" + json.dumps(init([])), 1, "boom")
    assert res.is_error and res.subtype == "no_result" and res.stderr == "boom"


def test_strict_schema_closes_nested_objects():
    schema = {"type": "object", "properties": {"a": {"type": "object", "properties": {}}},
              "$defs": {"B": {"properties": {"x": {"type": "string"}}}}}
    out = claude_cli.strict_schema(schema)
    assert out["additionalProperties"] is False
    assert out["properties"]["a"]["additionalProperties"] is False
    assert out["$defs"]["B"]["additionalProperties"] is False


def test_backend_refuses_tool_requests():
    req = {"model": "m", "messages": [{"role": "user", "content": "q"}], "tools": [{"name": "t"}]}
    with pytest.raises(NotImplementedError):
        asyncio.run(ClaudeCliBackend().call(req, None))


class FakeBudget:
    max_seconds = 100.0

    def usd_left(self):
        return 2.5

    def elapsed(self):
        return 40.0

    def charge(self, usage):
        self.charged = usage


class FakeTrace:
    path = None
    task_id = "t1"

    def __init__(self):
        self.events = []

    def log(self, kind, **kw):
        self.events.append((kind, kw))


def context() -> SimpleNamespace:
    return SimpleNamespace(llm=SimpleNamespace(model="claude-sonnet-5-5", effort=None), budget=FakeBudget(),
                           trace=FakeTrace(), tools=None)


def test_engine_argv_passes_prompt_limits_and_mcp():
    engine = cli_engine.ClaudeCliEngine()
    argv = engine.argv(context(), system="S", model="claude-sonnet-5-5", mcp_url="http://127.0.0.1:1/mcp",
                       schema=None, max_steps=200)
    assert argv[argv.index("--system-prompt") + 1] == "S"
    assert argv[argv.index("--max-turns") + 1] == "200"
    assert argv[argv.index("--max-budget-usd") + 1] == "2.5000"
    assert argv[argv.index("--allowedTools") + 1] == "mcp__harness"
    config = json.loads(argv[argv.index("--mcp-config") + 1])
    assert config["mcpServers"]["harness"]["url"] == "http://127.0.0.1:1/mcp"
    assert "--effort" not in argv
    assert engine.timeout_seconds(context()) == 60.0


def run_engine(monkeypatch, cli_stream: str):
    async def fake_run(argv, prompt, **kw):
        return claude_cli.parse_stream(cli_stream, 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    ctx = context()
    return asyncio.run(cli_engine.ClaudeCliEngine().run(ctx, "question", system="S")), ctx


def test_engine_refuses_a_run_that_offered_builtin_tools(monkeypatch):
    res, ctx = run_engine(monkeypatch, stream(init(["Bash", "mcp__harness__run_shell"]), result()))
    assert res.stopped_by == "error:builtin_tools" and res.text == ""
    assert any(kind == "engine.error" for kind, _ in ctx.trace.events)


def test_engine_accepts_the_structured_output_tool_only_with_a_schema(monkeypatch):
    async def fake_run(argv, prompt, **kw):
        return claude_cli.parse_stream(stream(init(["StructuredOutput", "mcp__harness__run_shell"]),
                                              result(structured_output={"answer": "x"})), 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    tool = {"name": "submit", "input_schema": {"type": "object", "properties": {"answer": {"type": "string"}}}}
    res = asyncio.run(cli_engine.ClaudeCliEngine().run(context(), "q", system="S", extra_tools=[tool],
                                                       stop_on={"submit"}))
    assert res.stopped_by == "submit" and res.tool_calls[0].input == {"answer": "x"}
    res, _ = run_engine(monkeypatch, stream(init(["StructuredOutput"]), result()))
    assert res.stopped_by == "error:builtin_tools"


def test_engine_returns_the_final_message(monkeypatch):
    res, ctx = run_engine(monkeypatch, stream(init(["mcp__harness__run_shell"]), result()))
    assert (res.text, res.stopped_by, res.iterations) == ("answer", "end_turn", 3)
    assert ctx.budget.charged.cost_usd == 0.25


def test_engine_starts_in_the_shell_folder(tmp_path):
    from sheldon.core.probes import ShellProbe

    ctx = context()
    ctx.tools = SimpleNamespace(probes={"run_shell": ShellProbe(cwd=str(tmp_path))})
    assert cli_engine.ClaudeCliEngine.start_folder(ctx) == tmp_path
    assert cli_engine.ClaudeCliEngine.start_folder(context()).name == "claude-cli"


def test_a_call_that_found_no_login_is_repeated(monkeypatch):
    import asyncio

    from sheldon.core import claude_cli

    results = [claude_cli.CliResult(text="Not logged in · Please run /login", is_error=True, subtype="success"),
               claude_cli.CliResult(text="done")]
    calls, waits = [], []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append(prompt)
        return results.pop(0)

    async def fake_sleep(seconds):
        waits.append(seconds)

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    monkeypatch.setattr(claude_cli.asyncio, "sleep", fake_sleep)
    res = asyncio.run(claude_cli.run(["claude"], "p", cwd=".", env={}, timeout_seconds=1))
    assert res.text == "done" and len(calls) == 2 and waits == [claude_cli.LOGIN_RETRY_SECONDS[0]]


def test_a_call_that_could_not_reach_the_api_is_repeated(monkeypatch):
    import asyncio

    from sheldon.core import claude_cli

    offline = claude_cli.CliResult(text="API Error: Unable to connect to API: SSL certificate verification "
                                        "failed (UNABLE_TO_GET_ISSUER_CERT_LOCALLY).", is_error=True,
                                   subtype="success")
    results = [offline, offline, claude_cli.CliResult(text="done")]
    waits = []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        return results.pop(0)

    async def fake_sleep(seconds):
        waits.append(seconds)

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    monkeypatch.setattr(claude_cli.asyncio, "sleep", fake_sleep)
    res = asyncio.run(claude_cli.run(["claude"], "p", cwd=".", env={}, timeout_seconds=1))
    assert res.text == "done" and waits == list(claude_cli.CONNECTION_RETRY_SECONDS[:2])
    assert claude_cli.is_connection_failure(offline) and not claude_cli.is_account_failure(offline)
    assert not claude_cli.is_connection_failure(claude_cli.CliResult(text="unable to connect to api"))


def test_a_call_that_never_reaches_the_api_stops_after_the_last_wait(monkeypatch):
    import asyncio

    from sheldon.core import claude_cli

    calls = []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append(prompt)
        return claude_cli.CliResult(text="API Error: fetch failed", is_error=True)

    async def fake_sleep(seconds):
        pass

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    monkeypatch.setattr(claude_cli.asyncio, "sleep", fake_sleep)
    res = asyncio.run(claude_cli.run(["claude"], "p", cwd=".", env={}, timeout_seconds=1))
    assert res.is_error and len(calls) == len(claude_cli.CONNECTION_RETRY_SECONDS) + 1


def test_other_failures_are_not_repeated(monkeypatch):
    import asyncio

    from sheldon.core import claude_cli

    calls = []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        calls.append(prompt)
        return claude_cli.CliResult(text="Credit balance is too low", is_error=True)

    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    res = asyncio.run(claude_cli.run(["claude"], "p", cwd=".", env={}, timeout_seconds=1))
    assert res.is_error and len(calls) == 1


def test_account_failures_are_told_apart_from_the_models_work():
    limit = claude_cli.CliResult(text="You've hit your 5-hour limit · resets 1:20pm (UTC)", is_error=True)
    login = claude_cli.CliResult(text="Not logged in · Please run /login", is_error=True)
    turns = claude_cli.CliResult(text="partial report", is_error=True, subtype="error_max_turns")
    plain = claude_cli.CliResult(text="the rate limit of this enzyme is ...")
    assert claude_cli.is_account_failure(limit) and claude_cli.is_account_failure(login)
    assert not claude_cli.is_account_failure(turns) and not claude_cli.is_account_failure(plain)


class FakeBridge:
    def __init__(self, *args, **kw):
        self.calls = []

    def start(self):
        return "http://127.0.0.1:1/mcp"

    def stop(self):
        pass


def run_engine_with_probes(monkeypatch, streams: list[str]):
    """The engine with a probe server, where the CLI returns `streams` in turn."""
    calls = []

    async def fake_run(argv, prompt, **kw):
        calls.append(argv)
        return claude_cli.parse_stream(streams[len(calls) - 1], 0, "")

    async def fake_sleep(seconds):
        pass

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    monkeypatch.setattr(cli_engine, "ProbeBridge", FakeBridge)
    monkeypatch.setattr(cli_engine.asyncio, "sleep", fake_sleep)
    ctx = context()
    ctx.tools = SimpleNamespace(probes={})
    return cli_engine.ClaudeCliEngine().run(ctx, "question", system="S"), ctx, calls


def init_with_server(status: str, tools: list[str]) -> dict:
    event = init(tools)
    event["mcp_servers"] = [{"name": "harness", "status": status, "source": "dynamic"}]
    return event


def test_parse_stream_reads_the_mcp_server_status():
    res = claude_cli.parse_stream(stream(init_with_server("failed", []), result()), 0, "")
    assert res.mcp_status == {"harness": "failed"}


def test_a_step_whose_probe_server_did_not_connect_is_repeated(monkeypatch):
    failed = stream(init_with_server("failed", []), result())
    connected = stream(init_with_server("connected", ["mcp__harness__run_shell"]), result())
    run, ctx, calls = run_engine_with_probes(monkeypatch, [failed, connected])
    res = asyncio.run(run)
    assert len(calls) == 2 and res.text == "answer"
    assert [kind for kind, _ in ctx.trace.events].count("engine.mcp_unconnected") == 1


def test_a_step_that_never_connects_raises(monkeypatch):
    failed = stream(init_with_server("failed", []), result())
    run, ctx, calls = run_engine_with_probes(monkeypatch, [failed] * cli_engine.MCP_CONNECT_ATTEMPTS)
    with pytest.raises(RuntimeError, match="probe server"):
        asyncio.run(run)
    assert len(calls) == cli_engine.MCP_CONNECT_ATTEMPTS


def test_a_step_cut_off_at_its_turn_cap_keeps_its_work_as_notes(monkeypatch):
    use = {"type": "assistant", "message": {"id": "m1", "content": [
        {"type": "text", "text": "Root markers are next."},
        {"type": "tool_use", "name": "mcp__harness__run_shell", "input": {"command": "grep -c NRT2 hits.paf"}}]}}
    out = {"type": "user", "message": {"content": [{"type": "tool_result", "content": [{"type": "text", "text": "287"}]}]}}
    cut = result(subtype="error_max_turns", is_error=True, result="")
    res, _ = run_engine(monkeypatch, stream(init(["mcp__harness__run_shell"]), use, out, cut))
    assert res.stopped_by == "error:error_max_turns"
    assert res.text == "Root markers are next.\n\n$ grep -c NRT2 hits.paf\n\n287"


def test_a_cli_ended_by_a_signal_raises(monkeypatch):
    async def fake_run(argv, prompt, **kw):
        return claude_cli.parse_stream(stream(init(["mcp__harness__run_shell"])), -9, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    with pytest.raises(RuntimeError, match="signal 9"):
        asyncio.run(cli_engine.ClaudeCliEngine().run(context(), "question", system="S"))
    assert not claude_cli.is_killed(claude_cli.parse_stream(stream(init([])), 1, ""))


def test_mcp_idle_wait_covers_the_longest_probe():
    probe_timeout = 1900.0
    env = claude_cli.environment(cli_engine.mcp_wait_environment(probe_timeout))
    assert int(env["CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT"]) > probe_timeout * 1000
    assert env["CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT"] == env["MCP_TOOL_TIMEOUT"]


def test_the_prompt_is_a_file_on_stdin_so_a_busy_event_loop_cannot_delay_it(tmp_path):
    import os
    import sys

    child = (
        "import json, os, stat, sys\n"
        "is_file = stat.S_ISREG(os.fstat(0).st_mode)\n"
        "print(json.dumps({'type': 'result', 'result': sys.stdin.buffer.read().decode('utf-8'), 'is_error': not is_file}))\n"
    )
    prompt = "a prompt with é and\nmore lines" * 1000
    res = asyncio.run(claude_cli._run_once([sys.executable, "-c", child], prompt, cwd=tmp_path, env=dict(os.environ),
                                           timeout_seconds=60))
    assert not res.is_error
    assert res.text == prompt


def test_prompt_cache_5m_sets_the_cli_variable_only_when_asked(monkeypatch):
    seen = []

    async def fake_run(argv, prompt, **kw):
        seen.append(kw["env"].get("FORCE_PROMPT_CACHING_5M"))
        return claude_cli.parse_stream(stream(init(["mcp__harness__run_shell"]), result()), 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    monkeypatch.delenv("FORCE_PROMPT_CACHING_5M", raising=False)
    asyncio.run(cli_engine.ClaudeCliEngine().run(context(), "q", system="S"))
    asyncio.run(cli_engine.ClaudeCliEngine(prompt_cache_5m=True).run(context(), "q", system="S"))
    assert seen == [None, "1"]


def test_model_param_sets_the_cli_model_and_none_keeps_the_run_model(monkeypatch):
    seen = []

    async def fake_run(argv, prompt, **kw):
        seen.append(argv[argv.index("--model") + 1])
        return claude_cli.parse_stream(stream(init(["mcp__harness__run_shell"]), result()), 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    ctx = context()
    asyncio.run(cli_engine.ClaudeCliEngine().run(ctx, "q", system="S"))
    asyncio.run(cli_engine.ClaudeCliEngine(model="claude-opus-5-5").run(ctx, "q", system="S"))
    assert seen == [ctx.llm.model, "claude-opus-5-5"]


def _form_call(form: dict) -> dict:
    return {"type": "assistant", "message": {"id": f"m{len(form)}", "content": [
        {"type": "tool_use", "name": "StructuredOutput", "input": form}]}}


SPENT = result(subtype="error_max_structured_output_retries", is_error=True, result="")
SCORES = {"answer": "h1 0.55; h2 0.93", "scores": [{"candidate": "h1", "score": 0.55}, {"candidate": "h2", "score": 0.93}]}


def test_parse_stream_keeps_the_last_form_attempt():
    res = claude_cli.parse_stream(stream(init(["StructuredOutput"]), _form_call({"answer": "x"}), _form_call(SCORES),
                                         SPENT), 0, "")
    assert res.last_form_attempt == SCORES and res.structured is None
    assert claude_cli.parse_stream(stream(init([]), result()), 0, "").last_form_attempt is None


@pytest.mark.parametrize("on", [False, True])
def test_a_run_whose_forms_were_all_rejected_keeps_the_last_one_only_when_on(monkeypatch, on):
    from sheldon.methods.sheldon.schemas import AtomicScoreResultOut  # noqa: PLC0415
    from sheldon.methods.stage import from_call  # noqa: PLC0415

    async def fake_run(argv, prompt, **kw):
        return claude_cli.parse_stream(stream(init(["StructuredOutput", "mcp__harness__run_shell"]),
                                              _form_call({"answer": "x"}), _form_call(SCORES), SPENT), 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    schema = AtomicScoreResultOut.model_json_schema()
    tool = {"name": "submit", "input_schema": schema}
    ctx = context()
    res = asyncio.run(cli_engine.ClaudeCliEngine(last_form_attempt_counts=on).run(
        ctx, "q", system="S", extra_tools=[tool], stop_on={"submit"}))
    out = from_call(res, "submit", AtomicScoreResultOut)
    if not on:
        assert res.stopped_by == "error:error_max_structured_output_retries" and out is None
        return
    assert res.stopped_by == "submit" and res.tool_calls[0].input == SCORES
    assert [s.candidate for s in out.scores] == ["h1", "h2"] and out.rule == "unclear" and out.sources == []
    [kept] = [e for kind, e in ctx.trace.events if kind == "engine.form_attempt_kept"]
    assert set(kept["missing"]) == {"rule", "finding", "sources", "observations"}


@pytest.mark.parametrize("all_required", [True, False])
def test_the_form_schema_requires_only_the_fields_without_a_default_when_asked(monkeypatch, all_required):
    from sheldon.methods.sheldon.schemas import AtomicScoreResultOut  # noqa: PLC0415

    sent = []

    async def fake_run(argv, prompt, **kw):
        sent.append(json.loads(argv[argv.index("--json-schema") + 1]))
        return claude_cli.parse_stream(stream(init(["StructuredOutput"]), result()), 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    tool = {"name": "submit", "input_schema": AtomicScoreResultOut.model_json_schema()}
    asyncio.run(cli_engine.ClaudeCliEngine(form_requires_all_fields=all_required).run(
        context(), "q", system="S", extra_tools=[tool], stop_on={"submit"}))
    required = set(sent[0].get("required", []))
    assert required == ({"answer", "rule", "finding", "sources", "observations", "scores"} if all_required else set())
    assert sent[0]["additionalProperties"] is False


# ---- a form the CLI accepted before it exited with no result event (accepted_form_counts) ----

def _form_with_id(form: dict, call_id: str) -> dict:
    return {"type": "assistant", "message": {"id": f"m-{call_id}", "content": [
        {"type": "tool_use", "id": call_id, "name": "StructuredOutput", "input": form}]}}


def _form_reply(call_id: str, accepted: bool) -> dict:
    text = "Structured output provided successfully" if accepted else "Output does not match required schema: x"
    return {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": call_id, "content": text, **({} if accepted else {"is_error": True})}]}}


def test_parse_stream_keeps_the_last_form_the_cli_accepted_and_not_a_rejected_one():
    good, bad = {"answer": "good"}, {"answer": "bad"}
    res = claude_cli.parse_stream(stream(init(["StructuredOutput"]), _form_with_id(good, "a"), _form_reply("a", True),
                                         _form_with_id(bad, "b"), _form_reply("b", False)), 0, "")
    assert res.subtype == "no_result" and res.accepted_form == good and res.last_form_attempt == bad
    plain = claude_cli.parse_stream(stream(init([]), {"type": "user", "message": {"content": "text only"}}, result()),
                                    0, "")
    assert plain.accepted_form is None and plain.subtype == "success"


def test_form_without_result_takes_the_accepted_form_only_after_a_clean_exit_with_no_result():
    form = {"answer": "x"}
    lost = claude_cli.parse_stream(stream(init(["StructuredOutput"]), _form_with_id(form, "a"), _form_reply("a", True)),
                                   0, "")
    kept = claude_cli.form_without_result(lost)
    assert kept.structured == form and not kept.is_error and kept.forms_without_result == 1
    assert kept.subtype == claude_cli.FORM_WITHOUT_RESULT and json.loads(kept.text) == form
    killed = claude_cli.parse_stream(stream(init(["StructuredOutput"]), _form_with_id(form, "a"),
                                            _form_reply("a", True)), -9, "")
    assert claude_cli.form_without_result(killed) is killed
    rejected = claude_cli.parse_stream(stream(init(["StructuredOutput"]), _form_with_id(form, "a"),
                                              _form_reply("a", False)), 0, "")
    assert claude_cli.form_without_result(rejected) is rejected
    finished = claude_cli.parse_stream(stream(init([]), result()), 0, "")
    assert claude_cli.form_without_result(finished) is finished


@pytest.mark.parametrize("keep", [False, True])
def test_a_resumed_part_with_no_result_gives_its_accepted_form_to_the_followup_only_when_kept(monkeypatch, keep):
    first, second = {"n": 1}, {"n": 2}
    parts = [claude_cli.CliResult(text="", structured=first, subtype="success", num_turns=2),
             claude_cli.parse_stream(stream(init(["StructuredOutput"]), _form_with_id(second, "a"),
                                            _form_reply("a", True)), 0, "")]

    async def fake(argv, prompt, **kw):
        return parts.pop(0)

    monkeypatch.setattr(claude_cli, "_run_gated", fake)
    monkeypatch.setattr(claude_cli, "forget_session", lambda env, s: None)
    monkeypatch.setattr(claude_cli.plan_gate, "is_enabled", lambda: False)
    seen = []

    def followup(res):
        seen.append(res.structured)
        return "send it again" if len(seen) == 1 else None

    res = asyncio.run(claude_cli.run(["claude", "-p", "--max-turns", "5"], "go", cwd=".", env={}, timeout_seconds=10,
                                     followup=followup, keep_accepted_form=keep))
    if keep:
        assert seen == [first, second] and res.structured == second and not res.is_error
        assert res.forms_without_result == 1
    else:
        assert seen == [first, None] and res.structured is None and res.subtype == "no_result"


@pytest.mark.parametrize("on", [False, True])
def test_the_engine_counts_an_accepted_form_with_no_result_event_only_when_on(monkeypatch, on):
    from sheldon.methods.sheldon.schemas import AtomicScoreResultOut  # noqa: PLC0415

    async def fake_run(argv, prompt, *, keep_accepted_form=False, **kw):
        res = claude_cli.parse_stream(stream(init(["StructuredOutput", "mcp__harness__run_shell"]),
                                             _form_with_id(SCORES, "a"), _form_reply("a", True)), 0, "")
        return claude_cli.form_without_result(res) if keep_accepted_form else res

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    tool = {"name": "submit", "input_schema": AtomicScoreResultOut.model_json_schema()}
    ctx = context()
    res = asyncio.run(cli_engine.ClaudeCliEngine(accepted_form_counts=on).run(
        ctx, "q", system="S", extra_tools=[tool], stop_on={"submit"}))
    kinds = [kind for kind, _ in ctx.trace.events]
    if not on:
        assert res.stopped_by == "error:no_result" and not res.tool_calls
        assert "engine.form_without_result" not in kinds
        return
    assert res.stopped_by == "submit" and res.tool_calls[0].input == SCORES
    [event] = [e for kind, e in ctx.trace.events if kind == "engine.form_without_result"]
    assert event["parts"] == 1 and event["subtype"] == claude_cli.FORM_WITHOUT_RESULT
