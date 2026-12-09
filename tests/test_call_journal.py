"""The call journal: a task started again after its process stopped gets the saved results of finished calls
and goes on in the saved CLI session of the call that was in progress."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

import pytest

from sheldon.core import claude_cli
from sheldon.core.journal import CallJournal
from sheldon.core.probes import ProbeResult, ProbeSet, Retrieval, ShellProbe
from sheldon.core.types import Usage
from sheldon.engines.claude_cli import engine as cli_engine


@pytest.fixture(autouse=True)
def fixed_executable(monkeypatch):
    monkeypatch.setenv("SHELDON_CLAUDE", "claude")


def test_keys_count_occurrences_of_the_same_request(tmp_path):
    j = CallJournal(tmp_path)
    a, b, c = j.key({"p": 1}), j.key({"p": 1}), j.key({"p": 2})
    assert a != b and a.endswith("_0") and b.endswith("_1") and c.endswith("_0")
    assert CallJournal(tmp_path).key({"p": 1}) == a


def test_put_replaces_the_session_mark(tmp_path):
    j = CallJournal(tmp_path)
    j.start_session("k_0", "sid")
    assert j.session_of("k_0") == "sid" and j.get("k_0") is None
    j.put("k_0", {"text": "x"})
    assert j.get("k_0") == {"text": "x"} and j.session_of("k_0") is None and j.replayed == 1


class Budget:
    max_seconds = None

    def __init__(self):
        self.charged = Usage()

    def usd_left(self):
        return None

    def elapsed(self):
        return 0.0

    def charge(self, usage):
        self.charged = self.charged + usage


class Trace:
    path = None
    task_id = "t1"

    def __init__(self, journal):
        self.journal = journal
        self.events = []

    def log(self, kind, **kw):
        self.events.append((kind, kw))


def context(journal, tools=None):
    return SimpleNamespace(llm=SimpleNamespace(model="claude-haiku-5-5", effort=None), budget=Budget(),
                           trace=Trace(journal), tools=tools)


def tool_set(tmp_path):
    tools = ProbeSet([ShellProbe(cwd=str(tmp_path))])
    tools.record_dir = tmp_path / "retrievals"
    return tools


def answer_stream():
    return "\n".join(json.dumps(e) for e in (
        {"type": "system", "subtype": "init", "model": "claude-haiku-5-5", "tools": ["mcp__harness__run_shell"]},
        {"type": "result", "subtype": "success", "is_error": False, "result": "answer", "num_turns": 2,
         "total_cost_usd": 0.5, "usage": {"input_tokens": 1, "output_tokens": 2}}))


def test_a_finished_step_is_replayed_with_its_retrievals_and_usage(tmp_path, monkeypatch):
    calls = []

    async def fake_run(argv, prompt, **kw):
        calls.append(kw)
        kw["on_session"]("sid-1")
        # The step's own command, recorded as `dispatch` records it.
        probe = view.probes["run_shell"]
        res = ProbeResult(summary="ran ls", evidence=[{"out": "a.txt"}])
        view.history.append((probe, res))
        view.record.append(Retrieval(f"r{len(view.record) + 1}", probe, {"command": "ls"}, res))
        return claude_cli.parse_stream(answer_stream(), 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    monkeypatch.setattr(cli_engine.ProbeBridge, "start", lambda self: "http://127.0.0.1:1/mcp")
    monkeypatch.setattr(cli_engine.ProbeBridge, "stop", lambda self: None)
    shared = tool_set(tmp_path)
    view = shared.view()
    first = asyncio.run(cli_engine.ClaudeCliEngine().run(context(CallJournal(tmp_path / "j"), view), "q",
                                                         system="S", tag="test"))
    assert first.text == "answer" and len(calls) == 1 and "resume_session" not in calls[0]

    shared2 = tool_set(tmp_path / "second")
    view = shared2.view()
    ctx = context(CallJournal(tmp_path / "j"), view)
    again = asyncio.run(cli_engine.ClaudeCliEngine().run(ctx, "q", system="S", tag="test"))
    assert len(calls) == 1
    assert (again.text, again.stopped_by, again.iterations) == ("answer", "end_turn", 2)
    assert ctx.budget.charged.cost_usd == 0.5
    assert [r.arguments for r in shared2.record] == [{"command": "ls"}]
    assert (shared2.record_dir / "r1.json").is_file()
    assert [id(res) for _p, res in view.history] == [id(shared2.record[0].result)]
    assert any(kind == "engine.replayed" for kind, _ in ctx.trace.events)


def test_a_step_in_progress_goes_on_in_its_saved_session(tmp_path, monkeypatch):
    config = tmp_path / "config"
    (config / "projects" / "w").mkdir(parents=True)
    (config / "projects" / "w" / "sid-9.jsonl").write_text("{}", encoding="utf-8")
    monkeypatch.setenv("SHELDON_CLAUDE_CONFIG_DIR", str(config))
    journal = CallJournal(tmp_path / "j")
    key = journal.key({"engine": "claude-cli", "tag": "t", "system": "S", "prompt": "q", "model": None,
                       "max_steps": None, "stop_on": [], "handin": False, "tools": [], "schema": None})
    journal.start_session(key, "sid-9")
    seen = []

    async def fake_run(argv, prompt, **kw):
        seen.append(kw.get("resume_session"))
        return claude_cli.parse_stream(answer_stream(), 0, "")

    monkeypatch.setattr(cli_engine.claude_cli, "run", fake_run)
    monkeypatch.setattr(cli_engine, "record_spend", lambda **kw: None)
    ctx = context(CallJournal(tmp_path / "j"))
    out = asyncio.run(cli_engine.ClaudeCliEngine().run(ctx, "q", system="S", tag="t"))
    assert seen == ["sid-9"] and out.text == "answer" and ctx.trace.journal.resumed == 1
    assert CallJournal(tmp_path / "j").session_of(key) is None


def test_the_cli_call_resumes_the_saved_session_and_keeps_it_when_cancelled(tmp_path, monkeypatch):
    argvs = []

    async def fake_once(argv, prompt, *, cwd, env, timeout_seconds):
        argvs.append((argv, prompt))
        return claude_cli.CliResult(text="done")

    forgotten = []
    monkeypatch.setattr(claude_cli, "_run_once", fake_once)
    monkeypatch.setattr(claude_cli, "forget_session", lambda env, s: forgotten.append(s))
    base = ["claude", "--no-session-persistence", "--max-turns", "5"]
    asyncio.run(claude_cli.run(base, "p", cwd=".", env={}, timeout_seconds=1, resume_session="sid-3"))
    argv, prompt = argvs[-1]
    assert argv[-2:] == ["--resume", "sid-3"] and "--no-session-persistence" not in argv
    assert prompt == claude_cli.RESTART_PROMPT and forgotten == ["sid-3"]

    started = []
    asyncio.run(claude_cli.run(base, "p", cwd=".", env={}, timeout_seconds=1, on_session=started.append))
    argv, _ = argvs[-1]
    assert argv[-2:] == ["--session-id", started[0]] and forgotten[-1] == started[0]

    async def stopped(argv, prompt, *, cwd, env, timeout_seconds):
        raise asyncio.CancelledError

    monkeypatch.setattr(claude_cli, "_run_once", stopped)
    forgotten.clear()
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(claude_cli.run(base, "p", cwd=".", env={}, timeout_seconds=1, on_session=started.append))
    assert forgotten == []


def test_plain_calls_replay_from_the_journal(tmp_path):
    from sheldon.core.llm import FakeLLM
    from sheldon.core.trace import Trace as RealTrace

    answers = iter(["reply 1", "reply 2"])
    llms = []

    async def ask():
        trace = RealTrace("t1")
        trace.journal = CallJournal(tmp_path / "j")
        llm = FakeLLM(responder=lambda prompt, schema: next(answers))
        llms.append(llm)
        with trace:
            return await llm._cached({"model": "m", "messages": [{"role": "user", "content": "q"}]}, None, "t")

    first = asyncio.run(ask())
    again = asyncio.run(ask())
    assert first.text == again.text == "reply 1" and again.cached
    assert len(llms[0].prompts) == 1 and llms[1].prompts == []
