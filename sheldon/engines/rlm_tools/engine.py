"""Recursive Language Models with the task's tools in the REPL.

Zhang, Kraska and Khattab (arXiv 2512.24601), github.com/alexzhang13/rlm. An
RLM puts its input in a Python REPL as `context` and has the model write code
over it, calling sub-models on pieces. On a benchmark whose evidence sits
behind tools -- a patient record, a telemetry stack -- there is nothing to put
in `context` but the task statement, so the tools are handed to the REPL as
functions (RLM's `custom_tools`). They are served from this process through
the probe bridge and the `sheldon_probes.py` shim the codex engine uses: the
RLM calls the same probe objects as every other engine, and every call lands
on the run's record. A tool's output kept in a variable is context in RLM's
own sense, and the one sentence `tools_note` adds to the task prompt says so.
The prompt is otherwise the one every `direct` arm is given.

This is a different engine from `rlm`, which gives the model a REPL and
nothing else. Use that one where the whole task fits in the prompt, and this
one where the task has to be investigated.

It needs the benchmark's sandbox and its network jail, and refuses to run
without them. The REPL executes model-written code, so the sandbox is what
keeps the answers out of reach; and RLM calls the model itself, so the jail's
model proxy is what keeps the API key out of the REPL -- the code inside holds
a token only that proxy accepts -- and what counts the spend: the proxy reads
the usage off every response, prices it as the harness prices its own calls,
and refuses a call once the task's dollars are gone.

RLM runs in a python that has the `rlms` package: this one by default, or
`engine_params.rlm_python` for an environment of its own.

    engine_params:
      rlm_python: /path/to/venv/bin/python
      max_iterations: 30          # RLM's own defaults
      max_depth: 1
      max_concurrent_subcalls: 4
      system_note: mechanism      # RLM's system prompt plus `MECHANISM_NOTE`
"""

from __future__ import annotations

import asyncio
import gzip
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path
from typing import Any

from sheldon.core import isolation
from sheldon.core.io import load_dotenv
from sheldon.core.llm import estimate_cost, normalize_base_url
from sheldon.core.netjail import NetJail, Spend, local_ports
from sheldon.core.registry import engines
from sheldon.core.types import RunContext
from sheldon.engines.base import Engine, EngineResult
from sheldon.engines.codex.engine import SHIM_TIMEOUT, _shim_source
from sheldon.engines.codex.probe_server import ProbeBridge

WORKER = Path(__file__).resolve().parent / "worker.py"

#: Added to the task prompt: the evidence is in the tools, and a tool's output
#: in a variable is context like any other.
TOOLS_NOTE = (
    "The task's data is not in `context`: reach it by calling the custom tools in "
    "your REPL, and keep what they return in variables to work over as your context."
)

#: Appended to RLM's own system prompt under `system_note: mechanism`. RLM acts
#: by writing ```repl``` blocks in plain text; a model used to function calling
#: may answer with a plan, or say it has no tools in this interface, and never
#: write one. This states the mechanism and changes nothing else.
MECHANISM_NOTE = (
    "This conversation has no function-calling tools. You act only by writing ```repl``` code "
    "blocks in your reply: the harness runs every such block in the REPL and sends you its "
    "printed output as the next message. Writing a block is how you call the functions listed "
    "above."
)

#: What each python's environment needs mounted for `import rlm` to work there.
_ROOTS: dict[str, list[str]] = {}


def environment_roots(python: str) -> list[str]:
    """The directories `python` needs to start and to import `rlm`: its
    environment, the interpreter under it, and the package itself."""
    if python not in _ROOTS:
        out = subprocess.run(  # noqa: S603 - the configured interpreter
            [python, "-c",
             "import json, os, sys, rlm; "
             "print(json.dumps([sys.prefix, sys.base_prefix, os.path.dirname(rlm.__file__)]))"],
            capture_output=True, text=True, timeout=120, check=False,
        )
        if out.returncode != 0:
            raise RuntimeError((out.stderr or out.stdout).strip().splitlines()[-1:] or ["failed"])
        _ROOTS[python] = [str(p) for p in json.loads(out.stdout.strip().splitlines()[-1])]
    return _ROOTS[python]


def tool_list(probes: Any) -> list[dict[str, str]]:
    """Name and one-line signature of each tool the REPL is given."""
    tools = []
    for name in sorted(probes.probes):
        probe = probes.probes[name]
        if getattr(probe, "server_side", False):
            continue  # the provider's own web tools: nothing to call from a REPL
        schema = probe.input_schema or {}
        required = set(schema.get("required") or [])
        args = ", ".join(
            f + ("" if f in required else "=None") for f in (schema.get("properties") or {})
        )
        description = " ".join((probe.description or "").split())
        tools.append({"name": name, "description": f"{name}({args}): {description}"})
    return tools


@engines.register("rlm_tools")
class RlmToolsEngine(Engine):
    name = "rlm_tools"
    blurb = "recursive language model with the task's tools in its REPL, sandboxed and jailed"

    def _python(self) -> str:
        return str(self.param("rlm_python") or sys.executable)

    def check(self) -> list[str]:
        python = self._python()
        if not Path(python).exists():
            return [f"engine_params.rlm_python not found: {python!r}"]
        try:
            environment_roots(python)
        except (RuntimeError, OSError, subprocess.TimeoutExpired, ValueError) as e:
            return [f"{python} cannot import the `rlm` package ({e}); "
                    "install `rlms` there or set engine_params.rlm_python"]
        return []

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
    ) -> EngineResult:
        problems = self.check()
        if problems:
            ctx.trace.log("engine.unavailable", engine=self.name, problems=problems)
            return EngineResult(text="", stopped_by="unavailable")
        sandbox = self._sandbox(ctx)
        if sandbox is None or sandbox.network:
            raise RuntimeError(
                "the rlm_tools engine runs only in a sandbox under the network jail: the "
                "REPL executes model-written code, and the jail's model proxy is what keeps "
                "the API key out of it. Use it on a benchmark that has the jail, with "
                "`network_jail: true`."
            )
        load_dotenv()  # the file beats a stale exported key, as everywhere else
        upstream = normalize_base_url(
            self.param("base_url", None) or os.environ.get("OPENAI_BASE_URL", "")
        )
        key = os.environ.get("OPENAI_API_KEY") or None
        if not upstream or not key:
            raise RuntimeError("rlm_tools needs OPENAI_BASE_URL and OPENAI_API_KEY")
        python = self._python()
        model = str(
            model or self.param("model", None) or getattr(getattr(ctx, "llm", None), "model", "")
        )
        timeout = float(
            self.param("max_timeout") or getattr(ctx.budget, "max_seconds", None) or 3600
        )
        text = f"{system}\n\n{prompt}" if system else prompt
        root_prompt = f"{text}\n\n{self.param('tools_note', TOOLS_NOTE)}"
        note = self.param("system_note")
        probe_timeout = float(self.param("probe_timeout", SHIM_TIMEOUT))

        bridge = (
            ProbeBridge(ctx.tools, asyncio.get_running_loop(), trace=ctx.trace,
                        timeout=probe_timeout)
            if ctx.tools else None
        )
        spend = Spend(estimate_cost, ctx.budget.usd_left())
        with tempfile.TemporaryDirectory(prefix="sheldon-rlm-") as tmp:
            task_dir = Path(tmp)
            work, logs = task_dir / "work", task_dir / "logs"
            work.mkdir()
            logs.mkdir()
            url = bridge.start() if bridge is not None else None
            tools: list[dict[str, str]] = []
            if url:
                (work / "sheldon_probes.py").write_text(
                    _shim_source(url, ctx.tools, probe_timeout), encoding="utf-8"
                )
                tools = tool_list(ctx.tools)
            shutil.copy2(WORKER, task_dir / "worker.py")
            ports = [urllib.parse.urlsplit(url).port] if url else []
            ports += [p for p in local_ports(dict(sandbox.env)) if p not in ports]
            jail = NetJail([p for p in ports if p], upstream, key, spend)
            await jail.start()
            job = {
                "work": str(work),
                "tools": tools,
                "model": model,
                "base_url": str(jail.model_base_url),
                "api_key": jail.token,
                "max_depth": int(self.param("max_depth", 1)),
                "max_iterations": int(self.param("max_iterations", 30)),
                "max_timeout": timeout,
                "max_concurrent_subcalls": int(self.param("max_concurrent_subcalls", 4)),
                "log_dir": str(logs),
                "context": text,
                "root_prompt": root_prompt,
                "system_note": MECHANISM_NOTE if note == "mechanism" else note,
            }
            (task_dir / "job.json").write_text(json.dumps(job), encoding="utf-8")
            argv = sandbox.wrap(
                jail.command([python, str(task_dir / "worker.py"),
                              str(task_dir / "job.json"), str(task_dir / "out.json")]),
                chdir=work,
                env={"HOME": str(work), "PYTHONDONTWRITEBYTECODE": "1"},
                extra_read_only=environment_roots(python),
                extra_writable=[task_dir, jail.dir],
            )
            carried = [*jail.ports, jail.model_port]
            ctx.trace.log("engine.network", engine=self.name, network=False, carried=carried)
            ctx.trace.log(
                "engine.isolated", engine=self.name, tag=tag,
                read_only=list(sandbox.read_only), writable=list(sandbox.writable),
                network=sandbox.network, env=isolation.redact_env(sandbox.env),
            )
            ctx.trace.log(
                "engine.start", engine=self.name, tag=tag, model=model, prompt=root_prompt,
                tools=[t["name"] for t in tools], system_note=job["system_note"],
                max_iterations=job["max_iterations"], max_depth=job["max_depth"],
                max_concurrent_subcalls=job["max_concurrent_subcalls"], timeout=timeout,
                usd_cap=spend.cap_usd,
            )
            stopped_by = None
            err = b""
            try:
                proc = await asyncio.create_subprocess_exec(
                    *argv, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                    start_new_session=True,
                )
                try:
                    _out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout + 120)
                except TimeoutError:
                    stopped_by = "timeout"
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    _out, err = await proc.communicate()
            finally:
                if bridge is not None:
                    bridge.stop()
                jail.stop()
            out_file = task_dir / "out.json"
            result: dict[str, Any] = {"error": "no result file"}
            if out_file.exists():
                try:
                    result = json.loads(out_file.read_text(encoding="utf-8"))
                except json.JSONDecodeError as exc:
                    result = {"error": f"unreadable result file: {exc}"}
            self._keep_logs(ctx, logs, err, tag)

        usage = spend.usage
        ctx.budget.charge(usage)
        if result.get("error"):
            stopped_by = stopped_by or ("budget" if spend.refusals else "error")
        text_out = str(result.get("response") or "")
        ctx.trace.log(
            "engine.rlm", engine=self.name, tag=tag, calls=usage.calls,
            usd=round(usage.cost_usd, 4), input_tokens=usage.input_tokens,
            cache_read_tokens=usage.cache_read_tokens, output_tokens=usage.output_tokens,
            refused=spend.refusals, seconds=result.get("seconds"), error=result.get("error"),
            traceback=(result.get("traceback") or "")[-1500:] or None, stopped_by=stopped_by,
            chars=len(text_out),
        )
        return EngineResult(text=text_out, usage=usage, stopped_by=stopped_by or "rlm")

    def _sandbox(self, ctx: RunContext) -> isolation.Sandbox | None:
        """The sandbox this task declares, merged with any a probe carries."""
        specs = []
        if getattr(ctx, "sandbox", None) is not None:
            specs.append(ctx.sandbox)
        probes = ctx.tools.probes.values() if ctx.tools else ()
        specs += [p.sandbox for p in probes if getattr(p, "sandbox", None) is not None]
        if not specs:
            return None
        merged = specs[0]
        for spec in specs[1:]:
            merged = merged.merged(spec)
        return merged

    def _keep_logs(self, ctx: RunContext, logs: Path, stderr: bytes | None, tag: str) -> None:
        """RLM's own trajectory log and the process's stderr, beside the trace.

        The log is kept compressed. RLM writes the REPL's variables into it on
        every iteration, so a call that holds a large result in a variable
        repeats it thirty times over: one such log ran to gigabytes.
        """
        if ctx.trace.path is None:
            return
        dest = ctx.trace.path.with_suffix(f".rlm.{tag or 'run'}")
        dest.mkdir(parents=True, exist_ok=True)
        for f in logs.iterdir():
            if f.is_file():
                with f.open("rb") as src, gzip.open(dest / f"{f.name}.gz", "wb", 1) as out:
                    shutil.copyfileobj(src, out)
        if stderr:
            (dest / "stderr.txt").write_bytes(stderr[-200_000:])
