"""The Claude Code CLI as a tool loop: Claude on a subscription login, with the
harness's probes as its only tools.

`toolloop` runs the turn loop in this process and calls a model API. This engine
gives the same step to one `claude -p` process instead, so a Claude model can
run on the subscription with no API key. Everything else is kept the harness's:

    system prompt   the caller's, in place of Claude Code's own (`--system-prompt`)
    tools           `ctx.tools`, served over MCP by `ProbeBridge`; every built-in
                    tool is off (`--tools ""`), so the model can act only through
                    the probes, which run in the benchmark's sandbox
    answer          the final message, as `toolloop` returns it

What stays Claude Code's is the loop itself: how a turn is sent, how a tool
result comes back, and context compaction. The model sees each probe as
`mcp__harness__<name>`.

A step that must end in a submit tool gets that tool's input schema as
`--json-schema`, and the structured output comes back as the call to it.
The schema lists every property as required (under `form_requires_all_fields:
false`, only the properties the tool's own schema requires), and the CLI ends a
run whose forms it rejected a set number of times with no structured output. Under
`last_form_attempt_counts: true` the last form the model tried then counts as
the call; the step's model gives the properties it left out their defaults.

The CLI can exit with code 0 and write no result event after it accepted a
form. Under `accepted_form_counts: true` the last form it accepted then counts
as the call, and a hand-in check runs on it as on any form.

Under `handin_resume: true` the engine takes a stage's hand-in check
(`handin_checks`): a form the check sends back goes to the same session with
`--resume` and the check's message, at most `check_retries` times, and the
model submits the form again. `handin_resume_stages` limits this to the named
stages (the first part of the step's tag); empty means every stage.

The per-task dollar budget is passed as `--max-budget-usd`; the CLI's cost is a
list-price figure on a subscription. `max_steps` becomes `--max-turns`.
`finish_on_budget` is not offered: a CLI run stopped by a limit gives no final
message. Each step's stream-json transcript is kept beside the task's trace.

    engine: claude-cli
    engine_params:
      max_steps: 200
      timeout_seconds: 14400   # when the budget sets no time limit
      probe_timeout: 1900      # seconds one probe call may take; above the shell's own timeout
      model: null              # this engine's model; null takes the run's model
      last_form_attempt_counts: false
      form_requires_all_fields: true
      accepted_form_counts: false
      handin_resume: false
      handin_resume_stages: []
      handin_resume_turns: 8   # turns a sent-back form gets at least, to look again before it submits

`model` lets one stage run on another model through `<stage>_engine: claude-cli` and
`<stage>_engine_params: {model: ...}` while the rest of the loop stays on the run's model.
"""

from __future__ import annotations

import asyncio
import json
import uuid
from pathlib import Path
from typing import Any

from sheldon.core import claude_cli
from sheldon.core.io import REPO_ROOT
from sheldon.core.llm import ToolCall, cli_effort
from sheldon.core.probes import ProbeResult, Retrieval, ShellProbe
from sheldon.core.registry import engines
from sheldon.core.spend import record_spend
from sheldon.core.types import RunContext, Usage
from sheldon.engines.base import Engine, EngineResult
from sheldon.engines.codex.engine import _terminal_schema
from sheldon.engines.codex.probe_server import ProbeBridge

#: The MCP server name, so the model sees each probe as `mcp__harness__<name>`.
SERVER = "harness"
#: Shell output is capped at 40,000 characters (`ShellProbe.max_output`); Claude
#: Code's default MCP output cap is lower.
MAX_MCP_OUTPUT_TOKENS = 40000
#: Claude Code's wait for the probe server to connect. Under load its default can pass
#: before the server answers, and the step then starts with no tool.
MCP_CONNECT_TIMEOUT_MS = 120000
#: Calls of one step whose probe server did not connect, and the wait between them.
MCP_CONNECT_ATTEMPTS = 3
MCP_RETRY_SECONDS = 10.0


def mcp_wait_environment(probe_timeout: float) -> dict[str, str]:
    """Claude Code's MCP waits, in milliseconds, for a probe that may run `probe_timeout` seconds.

    Claude Code ends a call that sends no progress for CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT
    (300 s by default) even inside MCP_TOOL_TIMEOUT, and a shell probe sends no progress
    while its command runs; so both waits are set past the bridge's own limit."""
    call_ms = str(int((probe_timeout + 60) * 1000))
    return {
        "MCP_TOOL_TIMEOUT": call_ms,
        "CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT": call_ms,
        "MCP_TIMEOUT": str(MCP_CONNECT_TIMEOUT_MS),
        "MAX_MCP_OUTPUT_TOKENS": str(MAX_MCP_OUTPUT_TOKENS),
    }
STRUCTURED_OUTPUT_TOOL = claude_cli.STRUCTURED_OUTPUT_TOOL


@engines.register("claude-cli")
class ClaudeCliEngine(Engine):
    name = "claude-cli"
    blurb = "Claude Code CLI on a subscription login, with only the harness's probes as tools"

    def check(self) -> list[str]:
        try:
            claude_cli.executable()
        except RuntimeError as e:
            return [str(e)]
        return []

    @property
    def takes_handin(self) -> bool:
        """Whether a stage gives this engine its hand-in check (`handin_resume`)."""
        return bool(self.param("handin_resume", False))

    def handin_followup(self, ctx: RunContext, handin: dict[str, Any] | None, schema_name: str | None,
                        tag: str, events: list[str]) -> Any:
        """The follow-up for `claude_cli.run` that sends a form back with the stage's check message, or None
        when this step takes no check."""
        stages = [str(x) for x in (self.param("handin_resume_stages", None) or [])]
        check = (handin or {}).get("check")
        if check is None or not schema_name or (stages and tag.split(".")[0] not in stages):
            return None
        left = [int((handin or {}).get("check_retries", 2))]

        def followup(res: claude_cli.CliResult) -> str | None:
            if left[0] <= 0 or not isinstance(res.structured, dict):
                return None
            problem = check(schema_name, res.structured)
            if not problem:
                return None
            left[0] -= 1
            events.append("rejected")
            ctx.trace.log("engine.handin_sent_back", engine=self.name, tag=tag, problem=str(problem)[:400],
                          left=left[0])
            return (f"The form you submitted was sent back: {problem} Fix this, then submit the whole form "
                    f"again with the {STRUCTURED_OUTPUT_TOOL} tool.")
        return followup

    def argv(self, ctx: RunContext, *, system: str | None, model: str, mcp_url: str | None,
             schema: dict | None, max_steps: int | None) -> list[str]:
        """The CLI command for one step; see the module docstring."""
        argv = claude_cli.base_argv(model, cli_effort(getattr(ctx.llm, "effort", None)))
        argv += ["--system-prompt", system or ""]
        if mcp_url:
            config = {"mcpServers": {SERVER: {"type": "http", "url": mcp_url}}}
            argv += ["--mcp-config", json.dumps(config), "--allowedTools", f"mcp__{SERVER}"]
        if schema is not None:
            argv += ["--json-schema", json.dumps(claude_cli.strict_schema(schema))]
        steps = max_steps if max_steps is not None else self.param("max_steps")
        if steps:
            # A CLI turn limit counts the turn that submits the answer; `answer_turns` keeps turns for it.
            argv += ["--max-turns", str(int(steps) + int(self.param("answer_turns", 0) or 0))]
        left = ctx.budget.usd_left()
        if left is not None:
            argv += ["--max-budget-usd", f"{left:.4f}"]
        return argv

    @staticmethod
    def start_folder(ctx: RunContext) -> Path:
        """The shell's own folder, else a neutral one.

        Claude Code names its start folder in the model's prompt, so it must be
        the folder the shell opens in. With no built-in tool the CLI reads no file there.
        """
        probes = getattr(getattr(ctx, "tools", None), "probes", None) or {}
        for probe in probes.values():
            if isinstance(probe, ShellProbe) and probe.cwd:
                return Path(probe.cwd)
        folder = REPO_ROOT / ".cache" / "claude-cli"
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    @staticmethod
    def _charge(ctx: RunContext, res: claude_cli.CliResult, model: str, tag: str) -> None:
        """Charge one CLI call to the task's budget and the spend ledger."""
        ctx.budget.charge(res.usage)
        record_spend(model=res.model or model, usage=res.usage, tag=tag or "claude-cli", api_key=None,
                     base_url="https://api.anthropic.com", task_id=getattr(ctx.trace, "task_id", None),
                     source="claude-cli", account=claude_cli.SUBSCRIPTION_ACCOUNT)

    def timeout_seconds(self, ctx: RunContext) -> float:
        """The time left in the task's budget, else `timeout_seconds`."""
        if ctx.budget.max_seconds is not None:
            return max(1.0, ctx.budget.max_seconds - ctx.budget.elapsed())
        return float(self.param("timeout_seconds", 14400))

    async def run(
        self,
        ctx: RunContext,
        prompt: str,
        *,
        system: str | None = None,
        extra_tools: list[dict[str, Any]] | None = None,
        stop_on: set[str] | None = None,
        max_steps: int | None = None,
        model: str | None = None,
        tag: str = "",
        handin: dict[str, Any] | None = None,
    ) -> EngineResult:
        """One step. With the task's call journal (`sheldon.core.journal`), a step that a stopped process had
        finished gives its saved result, and one it had in progress goes on in its saved CLI session."""
        journal = getattr(ctx.trace, "journal", None)
        if journal is None:
            return await self._run_live(ctx, prompt, system=system, extra_tools=extra_tools, stop_on=stop_on,
                                        max_steps=max_steps, model=model, tag=tag, handin=handin)
        key = journal.key({
            "engine": self.name, "tag": tag, "system": system, "prompt": prompt, "model": model,
            "max_steps": max_steps, "stop_on": sorted(stop_on or []), "handin": handin is not None,
            "tools": [t.get("name") for t in extra_tools or []],
            "schema": _terminal_schema(extra_tools, stop_on)[0],
        })
        saved = journal.get(key)
        if saved is not None:
            return replay_result(ctx, saved, tag)
        session = journal.session_of(key)
        resume = session if session and claude_cli.session_exists(claude_cli.environment(), session) else None
        if resume:
            journal.resumed += 1
            ctx.trace.log("engine.resumed_session", engine=self.name, tag=tag, session=resume)
        start = len(ctx.tools.history) if ctx.tools is not None else 0
        out = await self._run_live(ctx, prompt, system=system, extra_tools=extra_tools, stop_on=stop_on,
                                   max_steps=max_steps, model=model, tag=tag, handin=handin,
                                   on_session=lambda sid: journal.start_session(key, sid), resume_session=resume)
        journal.put(key, result_body(out, own_entries(ctx, start)))
        return out

    async def _run_live(
        self,
        ctx: RunContext,
        prompt: str,
        *,
        system: str | None = None,
        extra_tools: list[dict[str, Any]] | None = None,
        stop_on: set[str] | None = None,
        max_steps: int | None = None,
        model: str | None = None,
        tag: str = "",
        handin: dict[str, Any] | None = None,
        on_session: Any = None,
        resume_session: str | None = None,
    ) -> EngineResult:
        problems = self.check()
        if problems:
            ctx.trace.log("engine.unavailable", engine=self.name, problems=problems)
            return EngineResult(text="", stopped_by="unavailable")

        schema, schema_name = _terminal_schema(extra_tools, stop_on)
        if schema_name and not self.param("form_requires_all_fields", True):
            # The tool's own schema: a field with a default may be left out and takes its default.
            schema = next(t["input_schema"] for t in extra_tools or [] if t.get("name") == schema_name)
        probe_timeout = float(self.param("probe_timeout", 1900))
        bridge = (ProbeBridge(ctx.tools, asyncio.get_running_loop(), trace=ctx.trace, timeout=probe_timeout)
                  if ctx.tools else None)
        mcp_url = bridge.start() if bridge is not None else None
        model = model or self.param("model", None) or ctx.llm.model
        argv = self.argv(ctx, system=system, model=model, mcp_url=mcp_url, schema=schema, max_steps=max_steps)
        env = claude_cli.environment(mcp_wait_environment(probe_timeout))
        if self.param("prompt_cache_5m", False):
            # The CLI writes prompt cache with a 1 h lifetime by default; this variable makes it write 5 min entries.
            env["FORCE_PROMPT_CACHING_5M"] = "1"
        cwd = self.start_folder(ctx)
        events: list[str] = []
        followup = self.handin_followup(ctx, handin, schema_name, tag, events)
        more = ({"followup": followup, "followup_turns": int(self.param("handin_resume_turns", 8) or 0)}
                if followup is not None else {})
        if self.param("accepted_form_counts", False):
            more["keep_accepted_form"] = True
        if on_session is not None:
            more["on_session"] = on_session
        try:
            for attempt in range(1, MCP_CONNECT_ATTEMPTS + 1):
                # Only the first attempt goes on in a saved session; a repeat for the probe server starts afresh.
                saved = {"resume_session": resume_session} if resume_session and attempt == 1 else {}
                res = await claude_cli.run(argv, prompt, cwd=cwd, env=env,
                                           timeout_seconds=self.timeout_seconds(ctx), **more, **saved)
                self._charge(ctx, res, model, tag)
                status = res.mcp_status.get(SERVER)
                if bridge is None or status in (None, "connected"):
                    break
                ctx.trace.log("engine.mcp_unconnected", engine=self.name, tag=tag, status=status,
                              attempt=attempt, turns=res.num_turns)
                if attempt == MCP_CONNECT_ATTEMPTS:
                    # With no probe the model can only write tool calls as text; that text is not an answer.
                    raise RuntimeError(f"claude CLI could not connect to the probe server ({status}) "
                                       f"in {MCP_CONNECT_ATTEMPTS} attempts")
                await asyncio.sleep(MCP_RETRY_SECONDS)
        finally:
            if bridge is not None:
                bridge.stop()

        transcript = None
        if ctx.trace.path is not None:
            transcript = ctx.trace.path.with_suffix(f".claude.{tag or 'step'}.{uuid.uuid4().hex[:6]}.jsonl")
            transcript.write_text(res.stream, encoding="utf-8")
        ctx.trace.log(
            "engine.claude_cli", tag=tag, model=res.model, subtype=res.subtype, exit=res.exit_code,
            usd=round(res.usage.cost_usd, 4), api_calls=res.usage.calls, turns=res.num_turns,
            tools_offered=res.tools_offered, probe_calls=len(bridge.calls) if bridge is not None else 0,
            transcript=transcript.name if transcript else None,
        )
        if res.forms_without_result:
            ctx.trace.log("engine.form_without_result", engine=self.name, tag=tag, parts=res.forms_without_result,
                          subtype=res.subtype)
        # With `--json-schema` the CLI offers its own StructuredOutput tool for the final answer.
        unexpected = [t for t in res.tools_offered if not t.startswith(f"mcp__{SERVER}__")
                      and not (schema is not None and t == STRUCTURED_OUTPUT_TOOL)]
        if unexpected:
            # The model must act only through the probes; anything else breaks the comparison.
            ctx.trace.log("engine.error", engine=self.name, reason="built-in tools offered", tools=unexpected)
            return EngineResult(text="", usage=res.usage, stopped_by="error:builtin_tools", iterations=1)

        if (res.subtype == claude_cli.FORM_RETRIES_SPENT and schema_name and isinstance(res.last_form_attempt, dict)
                and self.param("last_form_attempt_counts", False)):
            form = res.last_form_attempt
            ctx.trace.log("engine.form_attempt_kept", engine=self.name, tag=tag,
                          missing=[k for k in (schema or {}).get("properties", {}) if k not in form])
            return EngineResult(text=json.dumps(form), usage=res.usage,
                                tool_calls=[ToolCall(name=schema_name, input=form)], stopped_by=schema_name,
                                iterations=res.num_turns, notes=work_log(res.stream), handin=events)

        if res.is_error or not (res.text or res.structured is not None):
            ctx.trace.log("engine.error", engine=self.name, subtype=res.subtype, code=res.exit_code,
                          text=res.text[-600:], stderr=res.stderr[-600:])
            if claude_cli.is_killed(res):
                # An empty answer here would be graded as the model's own wrong answer and never retried.
                raise RuntimeError(f"claude CLI was ended by signal {-res.exit_code} before it wrote a result")
            if claude_cli.is_account_failure(res) or claude_cli.is_connection_failure(res):
                # The text is the CLI's message, not the model's; as an answer it would be graded.
                raise RuntimeError(f"claude CLI call failed ({res.subtype}): {res.text[-300:]}")
            # A step cut off at its turn cap has no final message; what it wrote and ran
            # on the way is the only record of its work for the recovery call.
            text = res.text or (transcript_notes(res.stream) if res.subtype == "error_max_turns" else "")
            return EngineResult(text=text, usage=res.usage, stopped_by=f"error:{res.subtype}",
                                iterations=res.num_turns, notes=work_log(res.stream))

        calls: list[ToolCall] = []
        stopped_by = "end_turn"
        if schema_name:
            if isinstance(res.structured, dict):
                calls.append(ToolCall(name=schema_name, input=res.structured))
                stopped_by = schema_name
            else:
                ctx.trace.log("engine.schema_miss", engine=self.name, chars=len(res.text))
        text = json.dumps(res.structured) if calls else res.text
        return EngineResult(text=text, usage=res.usage, tool_calls=calls, stopped_by=stopped_by,
                            iterations=res.num_turns, notes=work_log(res.stream), handin=events)


def own_entries(ctx: RunContext, start: int) -> list[dict[str, Any]]:
    """The retrievals that this step made (its view's history from `start`, matched to the record), each as
    `ProbeSet._write_to` writes it."""
    tools = ctx.tools
    if tools is None:
        return []
    mine = {id(res) for _probe, res in tools.history[start:]}
    return [{"tool": r.probe.name, "arguments": r.arguments, "summary": r.result.summary, "ok": r.result.ok,
             "evidence": r.result.evidence} for r in tools.record if id(r.result) in mine]


def result_body(out: EngineResult, entries: list[dict[str, Any]]) -> dict[str, Any]:
    """What the call journal keeps of one step."""
    return {"text": out.text, "usage": out.usage.to_dict(), "stopped_by": out.stopped_by,
            "iterations": out.iterations, "handin": list(out.handin), "notes": out.notes,
            "tool_calls": [{"name": c.name, "input": c.input} for c in out.tool_calls],
            "retrievals": json.loads(json.dumps(entries, default=str))}


def replay_result(ctx: RunContext, body: dict[str, Any], tag: str) -> EngineResult:
    """The saved result of a step that a stopped process had finished. Its retrievals go back into the record
    (new ids, files written) and the view's history, and its usage is charged to the budget again, so the task
    counts it once. No spend row: nothing was spent now."""
    tools = ctx.tools
    restored = 0
    if tools is not None:
        for e in body.get("retrievals") or []:
            probe = tools.probes.get(e.get("tool", "")) or next(iter(tools.probes.values()), None)
            if probe is None:
                break
            result = ProbeResult(summary=e.get("summary", ""), ok=bool(e.get("ok", True)),
                                 evidence=list(e.get("evidence") or []))
            entry = Retrieval(f"r{len(tools.record) + 1}", probe, dict(e.get("arguments") or {}), result)
            tools.record.append(entry)
            tools._write(entry)
            tools.history.append((probe, result))
            restored += 1
    usage = Usage(**(body.get("usage") or {}))
    ctx.budget.charge(usage)
    ctx.trace.log("engine.replayed", tag=tag, usd=round(usage.cost_usd, 4), retrievals=restored,
                  stopped_by=body.get("stopped_by"))
    return EngineResult(text=body.get("text") or "", usage=usage,
                        tool_calls=[ToolCall(name=c["name"], input=c["input"]) for c in body.get("tool_calls") or []],
                        stopped_by=body.get("stopped_by"), iterations=int(body.get("iterations") or 0),
                        handin=list(body.get("handin") or []), notes=body.get("notes") or "")


#: Size of the work log that a checking step gets: the newest part of the transcript, with each
#: command output cut to its start.
WORK_LOG_CHARS = 60000
WORK_LOG_OUTPUT_CHARS = 1200


def work_log(stream: str) -> str:
    """The step's text, commands and the start of each output, sized for a checking step."""
    return transcript_notes(stream, max_chars=WORK_LOG_CHARS, output_chars=WORK_LOG_OUTPUT_CHARS)


def transcript_notes(stream: str, max_chars: int = 12000, output_chars: int = 1500) -> str:
    """The model's own text and each command's output, in order, from a stream-json
    transcript; the newest part when it is longer than `max_chars`."""
    parts: list[str] = []
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        content = (event.get("message") or {}).get("content") if isinstance(event, dict) else None
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict):
                continue
            if event.get("type") == "assistant" and block.get("type") == "text" and block.get("text"):
                parts.append(block["text"].strip())
            elif event.get("type") == "assistant" and block.get("type") == "tool_use":
                command = (block.get("input") or {}).get("command")
                if command:
                    parts.append(f"$ {str(command)[:output_chars]}")
            elif event.get("type") == "user" and block.get("type") == "tool_result":
                body = block.get("content")
                if isinstance(body, list):
                    body = "\n".join(str(b.get("text", "")) for b in body if isinstance(b, dict))
                if body:
                    parts.append(str(body)[:output_chars])
    notes = "\n\n".join(parts)
    return notes[-max_chars:]
