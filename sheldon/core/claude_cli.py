"""One `claude -p` process: the Claude Code CLI, signed in with a subscription,
in place of an API key.

Used twice: by `ClaudeCliBackend` for plain calls (no tools, the harness's own
system prompt) and by the `claude-cli` engine for tool steps, where the CLI runs
the turn loop but every tool it has is one of the harness's probes.

The CLI reads its login from `CLAUDE_CONFIG_DIR`. `SHELDON_CLAUDE_CONFIG_DIR`
sets it for these calls, so the login folder can differ from the one the calling
shell uses. The child gets no other `CLAUDE*` or `ANTHROPIC*` variable: a parent
Claude Code session changes CLI behaviour through them, and an
`ANTHROPIC_API_KEY` would bill the API instead of the subscription.

The prompt goes in on stdin; a long prompt overflows the Windows command line.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable

from sheldon.core import plan_gate
from sheldon.core.types import Usage

#: Kept from the parent environment: the login.
KEPT_VARIABLES = ("CLAUDE_CODE_OAUTH_TOKEN",)
#: The ledger's name for the subscription login, which has no API key to fingerprint.
SUBSCRIPTION_ACCOUNT = "claude-subscription"


def executable() -> str:
    """The CLI binary: `SHELDON_CLAUDE` if set, else `claude` on PATH.

    On Windows the npm `claude.cmd` shim is skipped for the `claude.exe` it
    starts, because cmd.exe re-parses the quotes in a JSON argument.
    """
    override = os.environ.get("SHELDON_CLAUDE")
    if override:
        return override
    found = shutil.which("claude")
    if not found:
        raise RuntimeError("claude CLI not found on PATH; install Claude Code or set SHELDON_CLAUDE")
    if sys.platform == "win32":
        exe = Path(found).parent / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
        if exe.exists():
            return str(exe)
    return found


def environment(extra: dict[str, str] | None = None) -> dict[str, str]:
    """The child's environment; see the module docstring."""
    env = {
        k: v for k, v in os.environ.items()
        if not (k.startswith("CLAUDE") or k.startswith("ANTHROPIC")) or k in KEPT_VARIABLES
    }
    config_dir = os.environ.get("SHELDON_CLAUDE_CONFIG_DIR")
    if config_dir:
        env["CLAUDE_CONFIG_DIR"] = config_dir
    # claude.ai account connectors must not reach the model.
    env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"
    # CLAUDE.md discovery walks every parent folder, so a user CLAUDE.md would load as a project file.
    env["CLAUDE_CODE_DISABLE_CLAUDE_MDS"] = "1"
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    env["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
    env["DISABLE_AUTOUPDATER"] = "1"
    env.update(extra or {})
    return env


def base_argv(model: str, effort: str | None) -> list[str]:
    """Flags every call shares: print mode, the transcript as stream-json, no
    built-in tool, no MCP server but those passed, no settings file, no skill,
    and no session left on disk."""
    argv = [executable(), "-p", "--output-format", "stream-json", "--verbose",
            "--model", model, "--tools", "", "--strict-mcp-config", "--setting-sources", "",
            "--disable-slash-commands", "--no-session-persistence"]
    if effort:
        argv += ["--effort", effort]
    return argv


@dataclass
class CliResult:
    """What one `claude -p` process returned."""

    text: str
    structured: Any = None
    usage: Usage = field(default_factory=Usage)
    model: str = ""
    is_error: bool = False
    subtype: str = ""
    exit_code: int = 0
    stderr: str = ""
    #: the raw stream-json lines, for the transcript
    stream: str = ""
    tool_uses: list[str] = field(default_factory=list)
    #: the tools the CLI offered the model, from its init event
    tools_offered: list[str] = field(default_factory=list)
    #: each MCP server's connection status from the init event, for example "connected" or "failed"
    mcp_status: dict[str, str] = field(default_factory=dict)
    num_turns: int = 0
    #: the plan's limit windows from the last `rate_limit_info` event of the stream (see plan_gate)
    plan_windows: dict[str, dict] = field(default_factory=dict)
    #: the input of the last `StructuredOutput` call, which the CLI may have rejected against the schema
    last_form_attempt: Any = None
    #: the input of the last `StructuredOutput` call that the CLI accepted against the schema
    accepted_form: Any = None
    #: how many parts of the call gave their accepted form as the answer for lack of a result event
    forms_without_result: int = 0


#: The CLI's own tool that carries the `--json-schema` answer; it runs no command.
STRUCTURED_OUTPUT_TOOL = "StructuredOutput"

#: The subtype of a run that ended with exit code 0 and no result event after the CLI accepted a form, when
#: that form is taken as the answer (`form_without_result`).
FORM_WITHOUT_RESULT = "form_without_result"

#: The result subtype of a run whose every `StructuredOutput` call the CLI rejected against the schema.
FORM_RETRIES_SPENT = "error_max_structured_output_retries"


#: Waits before each repeat of a call that found no login. The CLI checks the
#: login before its first turn, so such a call did no work and spent nothing.
LOGIN_RETRY_SECONDS = (15.0, 45.0, 120.0)


#: Waits before each repeat of a call that could not reach the API. A network that is coming back
#: (for example after the computer wakes) can need minutes before the API certificate checks pass.
CONNECTION_RETRY_SECONDS = (30.0, 60.0, 120.0, 300.0, 600.0)

#: Phrases of CLI results that report that the API could not be reached.
CONNECTION_FAILURES = ("unable to connect to api", "certificate verification failed", "econnreset",
                       "econnrefused", "etimedout", "fetch failed")


def is_connection_failure(res: CliResult) -> bool:
    """Whether the CLI stopped because it could not reach the API; the text is not the model's work."""
    text = (res.text or res.stderr or "").lower()
    return res.is_error and any(phrase in text for phrase in CONNECTION_FAILURES)


def is_login_failure(res: CliResult) -> bool:
    """Whether the CLI stopped because it could not read its login.

    A login folder on a bind mount from the host can fail a read under load;
    the CLI then reports that it is not logged in, although the login is valid.
    """
    return res.is_error and "not logged in" in (res.text or res.stderr or "").lower()


#: Phrases of CLI results that report the account, not the model's work.
ACCOUNT_FAILURES = ("not logged in", "hit your", "usage limit", "credit balance", "rate limit")


def is_killed(res: CliResult) -> bool:
    """Whether a signal (for example the kernel's out-of-memory killer) ended the CLI before it wrote
    a result. Such a call says nothing about the model's work."""
    return res.subtype == "no_result" and res.exit_code < 0


#: Repeats of a call that reached the plan limit, each after the limit reset.
PLAN_LIMIT_REPEATS = 3

#: Phrases of CLI results that report a limit of the plan.
PLAN_LIMIT_FAILURES = ("hit your", "usage limit", "rate limit")


def is_plan_limit(res: CliResult) -> bool:
    """Whether the CLI stopped because the plan's limit was reached."""
    text = (res.text or res.stderr or "").lower()
    return res.is_error and any(phrase in text for phrase in PLAN_LIMIT_FAILURES)


def is_account_failure(res: CliResult) -> bool:
    """Whether the CLI stopped for the login or the plan's limits, before or during the model's work."""
    text = (res.text or res.stderr or "").lower()
    return res.is_error and any(phrase in text for phrase in ACCOUNT_FAILURES)


async def ensure_folder(folder: Path, attempts: int = 4, wait_seconds: float = 5.0) -> None:
    """Make `folder` if it is missing; an I/O error of a bind mount under load is tried again."""
    for attempt in range(attempts):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            return
        except OSError:
            if attempt == attempts - 1:
                raise
            await asyncio.sleep(wait_seconds)


async def run(argv: list[str], prompt: str, *, cwd: str | Path, env: dict[str, str],
              timeout_seconds: float, followup: Callable[[CliResult], str | None] | None = None,
              followup_turns: int = 0, keep_accepted_form: bool = False,
              on_session: Callable[[str], None] | None = None, resume_session: str | None = None) -> CliResult:
    """Run one CLI process to completion and read its `result` event.

    With `followup`, the session is kept on disk, and each finished result is given to `followup`: a message it
    returns goes to the same session with `--resume` (with at least `followup_turns` turns), and the parts are
    joined; None ends the call. `followup` sets its own limit.

    With `keep_accepted_form`, a process that exits with code 0 and no result event after the CLI accepted a
    form gives that form as its answer (`form_without_result`), before `followup` sees it.

    A call that found no login is repeated after each of `LOGIN_RETRY_SECONDS`, and a call that could
    not reach the API after each of `CONNECTION_RETRY_SECONDS`; such a repeat starts the session again.

    With the plan gate on (plan_gate), each process waits while the shared state shows the plan limit, and
    the CLI keeps its session on disk. A call that reached the plan limit marks the limit until its reset time
    (from the CLI's reading, else its text, else a small probe call every `plan_gate.CHECK_SECONDS`), and after
    the reset the same session goes on with `--resume`, at most `PLAN_LIMIT_REPEATS` times. The returned result
    joins the parts: the last part's answer, the sums of usage and turns, all streams.

    With `on_session`, every session is kept on disk and its id is given to `on_session` before the process
    starts (the call journal records it). With `resume_session`, the call goes on in that saved session of a
    stopped process, with `RESTART_PROMPT`, in place of a fresh start.

    The session's files are deleted at the end, but not when the coroutine is cancelled: a call stopped with
    its process keeps its session for a later `resume_session`."""
    gated = plan_gate.is_enabled()
    sessions: list[str] = []
    cancelled = [False]

    def fresh_argv() -> list[str]:
        if not gated and followup is None and on_session is None:
            return argv
        sessions.append(str(uuid.uuid4()))
        if on_session is not None:
            on_session(sessions[-1])
        return session_argv(argv, sessions[-1])

    async def call(args: list[str], text: str) -> CliResult:
        res = await _run_gated(args, text, cwd=cwd, env=env, timeout_seconds=timeout_seconds)
        return form_without_result(res) if keep_accepted_form else res

    try:
        if resume_session:
            sessions.append(resume_session)
            res = await call(restart_argv(argv, resume_session), RESTART_PROMPT)
        else:
            res = await call(fresh_argv(), prompt)
        logins, connections = list(LOGIN_RETRY_SECONDS), list(CONNECTION_RETRY_SECONDS)
        plan_repeats = PLAN_LIMIT_REPEATS
        while True:
            if is_login_failure(res) and logins:
                delay, why = logins.pop(0), "found no login"
            elif is_connection_failure(res) and connections:
                delay, why = connections.pop(0), "could not reach the API"
            elif gated and is_plan_limit(res) and plan_repeats > 0:
                plan_repeats -= 1
                until = plan_gate.reset_of_limit(res.plan_windows, res.text, time.time())
                while until is None:
                    until = await _probe_reset(argv, cwd=cwd, env=env)
                plan_gate.close_until(until)
                print(f"  claude CLI reached the plan limit; the session goes on after the reset at "
                      f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(until))}", file=sys.stderr)
                part = await call(resume_argv(argv, sessions[-1], res), CONTINUE_PROMPT)
                res = joined(res, part)
                continue
            else:
                message = followup(res) if followup is not None and sessions else None
                if not message:
                    return res
                more = resume_argv(argv, sessions[-1], res)
                if followup_turns and "--max-turns" in more[:-1]:
                    i = more.index("--max-turns") + 1
                    more[i] = str(max(int(more[i]), int(followup_turns)))
                part = await call(more, message)
                res = joined(res, part)
                continue
            print(f"  claude CLI {why}; repeating the call in {delay:.0f}s", file=sys.stderr)
            await asyncio.sleep(delay)
            res = await call(fresh_argv(), prompt)
    except BaseException as e:
        # A cancelled call (its process stopped) keeps its sessions for a later `resume_session`.
        cancelled[0] = not isinstance(e, Exception)
        raise
    finally:
        if not cancelled[0]:
            for session in sessions:
                forget_session(env, session)


def form_without_result(res: CliResult) -> CliResult:
    """`res` with its accepted form as the answer when the process exited with code 0 and wrote no result event
    after the CLI accepted a `StructuredOutput` form; any other result unchanged. Usage stays as read: without a
    result event the stream carries no cost."""
    if res.subtype != "no_result" or res.exit_code != 0 or not isinstance(res.accepted_form, dict):
        return res
    return replace(res, text=json.dumps(res.accepted_form), structured=res.accepted_form, is_error=False,
                   subtype=FORM_WITHOUT_RESULT, forms_without_result=res.forms_without_result + 1)


#: The prompt of a session that goes on after the plan limit reset.
CONTINUE_PROMPT = "Continue from where you stopped."
#: The prompt of a saved session that goes on after the process that ran it stopped.
RESTART_PROMPT = ("The process that ran this session stopped. Continue from where you stopped; the tools work "
                  "again. Files that you wrote are still there.")


def session_argv(argv: list[str], session: str) -> list[str]:
    """`argv` with its session kept on disk under the id `session`."""
    return [a for a in argv if a != "--no-session-persistence"] + ["--session-id", session]


def restart_argv(argv: list[str], session: str) -> list[str]:
    """`argv` that goes on with the saved session `session` of a stopped process. Its turn and dollar limits
    stay as in `argv`: what the stopped part spent is not known."""
    return [a for a in argv if a != "--no-session-persistence"] + ["--resume", session]


def session_exists(env: dict[str, str], session: str) -> bool:
    """Whether the CLI's file of the session `session` is in the login folder."""
    config = Path(env.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    return any(config.glob(f"projects/*/{session}.jsonl"))


def resume_argv(argv: list[str], session: str, used: CliResult) -> list[str]:
    """`argv` that goes on with the session `session`, with the turns and the dollars that `used` spent taken
    from its `--max-turns` and `--max-budget-usd`."""
    out = [a for a in argv if a != "--no-session-persistence"]
    for flag, spent, least, form in (("--max-turns", used.num_turns, 1, "{:d}"),
                                     ("--max-budget-usd", used.usage.cost_usd, 0.0001, "{:.4f}")):
        if flag in out[:-1]:
            i = out.index(flag) + 1
            value = type(least)(out[i]) - spent
            out[i] = form.format(type(least)(max(value, least)))
    return out + ["--resume", session]


def joined(first: CliResult, then: CliResult) -> CliResult:
    """One result for a session in two parts: the answer and status of `then`; usage, turns, tools and streams
    of both."""
    return CliResult(
        text=then.text, structured=then.structured, usage=first.usage + then.usage,
        model=then.model or first.model, is_error=then.is_error, subtype=then.subtype, exit_code=then.exit_code,
        stderr=then.stderr, stream=f"{first.stream}\n{then.stream}" if first.stream else then.stream,
        tool_uses=first.tool_uses + then.tool_uses, tools_offered=then.tools_offered or first.tools_offered,
        mcp_status=then.mcp_status or first.mcp_status, num_turns=first.num_turns + then.num_turns,
        plan_windows=plan_gate.merge(first.plan_windows, then.plan_windows),
        last_form_attempt=then.last_form_attempt if then.last_form_attempt is not None else first.last_form_attempt,
        accepted_form=then.accepted_form if then.accepted_form is not None else first.accepted_form,
        forms_without_result=first.forms_without_result + then.forms_without_result)


def forget_session(env: dict[str, str], session: str) -> None:
    """Delete the CLI's files of the session `session`: `projects/<folder>/<session>.jsonl` and the folder
    `projects/<folder>/<session>` in the login folder."""
    config = Path(env.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    for path in config.glob(f"projects/*/{session}.jsonl"):
        path.unlink(missing_ok=True)
    for path in config.glob(f"projects/*/{session}"):
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)


async def _probe_reset(argv: list[str], *, cwd: str | Path, env: dict[str, str]) -> float | None:
    """One small call with the model of `argv`, to read the plan's state: now when the limit has reset, the
    reset time that it reports, else None after a wait of `plan_gate.CHECK_SECONDS`."""
    model = argv[argv.index("--model") + 1] if "--model" in argv[:-1] else ""
    probe = await _run_once(base_argv(model, None) + ["--system-prompt", ""], "Reply with OK.", cwd=cwd, env=env,
                            timeout_seconds=300)
    plan_gate.record(probe.plan_windows)
    if not is_plan_limit(probe):
        return time.time()
    until = plan_gate.reset_of_limit(probe.plan_windows, probe.text, time.time())
    if until is None:
        await asyncio.sleep(plan_gate.CHECK_SECONDS)
    return until


async def _run_gated(argv: list[str], prompt: str, *, cwd: str | Path, env: dict[str, str],
                     timeout_seconds: float) -> CliResult:
    """One CLI process after the plan gate opens; its plan readings go to the shared state."""
    await plan_gate.wait_until_open()
    res = await _run_once(argv, prompt, cwd=cwd, env=env, timeout_seconds=timeout_seconds)
    plan_gate.record(res.plan_windows)
    return res


async def _run_once(argv: list[str], prompt: str, *, cwd: str | Path, env: dict[str, str],
                    timeout_seconds: float) -> CliResult:
    # The prompt goes in as a file, not a pipe: the CLI waits only 3 s for stdin data, and a pipe gets its data
    # only when this event loop is free, which other tasks' synchronous work can delay past that wait.
    with tempfile.TemporaryFile() as stdin:
        stdin.write(prompt.encode("utf-8"))
        stdin.flush()
        stdin.seek(0)
        proc = await asyncio.create_subprocess_exec(
            *argv, cwd=str(cwd), env=env,
            stdin=stdin, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            # The stream of a long run is one line per event; the default 64 KiB line cap is too small.
            limit=64 * 1024 * 1024,
        )
        try:
            out, err = await asyncio.wait_for(proc.communicate(), timeout_seconds)
        except TimeoutError:
            proc.kill()
            await proc.wait()
            return CliResult(text="", is_error=True, subtype="timeout", exit_code=-1,
                             stderr=f"timed out after {timeout_seconds:.0f}s")
    return parse_stream(out.decode("utf-8", errors="replace"), proc.returncode or 0,
                        err.decode("utf-8", errors="replace"))


def parse_stream(stream: str, exit_code: int, stderr: str) -> CliResult:
    """A `CliResult` from stream-json output. Cost is the CLI's own
    `total_cost_usd`, which on a subscription is a list-price figure, not a bill."""
    result: dict[str, Any] | None = None
    model = ""
    offered: list[str] = []
    mcp_status: dict[str, str] = {}
    message_ids: set[str] = set()
    tool_uses: list[str] = []
    plan_windows: dict[str, dict] = {}
    last_form_attempt: Any = None
    form_inputs: dict[str, Any] = {}
    accepted_form: Any = None
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event.get("rate_limit_info"), dict):
            plan_windows = plan_gate.merge(plan_windows, plan_gate.windows_of(event["rate_limit_info"]))
            continue
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            model = event.get("model") or model
            offered = list(event.get("tools") or [])
            mcp_status = {s.get("name", ""): s.get("status", "") for s in event.get("mcp_servers") or []}
        elif kind == "assistant":
            message = event.get("message") or {}
            if message.get("id"):
                message_ids.add(message["id"])
            for block in message.get("content") or []:
                if block.get("type") == "tool_use":
                    tool_uses.append(block.get("name", ""))
                    if block.get("name") == STRUCTURED_OUTPUT_TOOL:
                        last_form_attempt = block.get("input")
                        form_inputs[str(block.get("id", ""))] = block.get("input")
        elif kind == "user":
            content = (event.get("message") or {}).get("content")
            for block in content if isinstance(content, list) else []:
                if (isinstance(block, dict) and block.get("type") == "tool_result"
                        and str(block.get("tool_use_id", "")) in form_inputs and not block.get("is_error")):
                    accepted_form = form_inputs[str(block["tool_use_id"])]
        elif kind == "result":
            result = event
    if result is None:
        return CliResult(text="", is_error=True, subtype="no_result", exit_code=exit_code, stderr=stderr,
                         stream=stream, model=model, tool_uses=tool_uses, tools_offered=offered,
                         mcp_status=mcp_status, plan_windows=plan_windows, last_form_attempt=last_form_attempt,
                         accepted_form=accepted_form)
    u = result.get("usage") or {}
    usage = Usage(
        calls=max(len(message_ids), 1),
        input_tokens=int(u.get("input_tokens") or 0),
        output_tokens=int(u.get("output_tokens") or 0),
        cache_read_tokens=int(u.get("cache_read_input_tokens") or 0),
        cache_write_tokens=int(u.get("cache_creation_input_tokens") or 0),
        cost_usd=float(result.get("total_cost_usd") or 0.0),
    )
    return CliResult(
        text=str(result.get("result") or ""),
        structured=result.get("structured_output"),
        usage=usage,
        model=model,
        is_error=bool(result.get("is_error")),
        subtype=str(result.get("subtype") or ""),
        exit_code=exit_code,
        stderr=stderr,
        stream=stream,
        tool_uses=tool_uses,
        tools_offered=offered,
        mcp_status=mcp_status,
        num_turns=int(result.get("num_turns") or 0),
        plan_windows=plan_windows,
        last_form_attempt=last_form_attempt,
        accepted_form=accepted_form,
    )


def strict_schema(schema: Any) -> Any:
    """`additionalProperties: false` on every object that does not set it, as
    structured output requires."""
    if isinstance(schema, dict):
        out = {k: strict_schema(v) for k, v in schema.items()}
        if out.get("type") == "object" or "properties" in out:
            out.setdefault("additionalProperties", False)
        return out
    if isinstance(schema, list):
        return [strict_schema(v) for v in schema]
    return schema
