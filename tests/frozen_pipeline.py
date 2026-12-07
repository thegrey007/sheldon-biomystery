"""Scripted model that drives the whole contender loop offline (61 / 62a / 62b).

Stateless and deterministic per task: every answer is a function of the prompt alone, so two runs of the same
code send the same requests whatever order concurrent tasks interleave in.
"""
import json
import re

from sheldon import smoke

_ORIG_TOOLS = smoke.scripted_tools_for
_ORIG_PLAIN = smoke.scripted
PIECES = [("flip rows", "geometry"), ("flip columns", "geometry"), ("identity", "none"), ("transpose", "none"),
          ("shift colours", "colour"), ("swap colours", "colour"), ("rotate", "turn"), ("rotate twice", "turn")]
WORDS = ["amber", "basalt", "cedar", "delta", "ember", "fjord", "garnet", "harbor", "indigo", "juniper", "kelp",
         "lagoon", "marble", "nectar", "onyx", "pumice", "quartz", "russet", "sienna", "tundra", "umber", "violet",
         "willow", "xenon", "yarrow", "zephyr", "acorn", "birch", "cobalt", "dune", "elm", "flint", "glacier",
         "hazel", "iris", "jade", "krill", "lichen", "moss", "nickel", "olive", "pebble", "quill", "reef", "slate",
         "thistle", "upland", "vale", "wren", "yew", "zinc"]
MARK = "FROZEN-PRINTED"


def ids(pattern, text):
    return list(dict.fromkeys(re.findall(pattern, text)))


def section(text, head):
    if head not in text:
        return ""
    return re.split(r"\n\*\*[A-Z][^*\n]*\*\*\n", text.split(head, 1)[1], maxsplit=1)[0]


def contenders(prompt):
    if "**Live pieces**" in prompt or "Tests run" in prompt:  # a later list step: add nothing
        return {"groups": [], "pieces": []}
    return {"groups": [{"name": "rule", "answers": "the transformation"}],
            "pieces": [{"group": "rule", "statement": f"The rule is {v}.", "value": v, "kind": k} for v, k in PIECES]}


def tests(prompt):
    live = ids(r"\b(h\d+)\b", section(prompt, "**Live pieces**"))
    if len(live) < 3:
        return {"tests": []}
    done = len(ids(r"\[(t\d+)\]", section(prompt, "**Tests already run**")))
    out = []
    for i in range(9):
        w1, w2, w3 = (WORDS[(done * 3 + i * 3 + k) % len(WORDS)] for k in range(3))
        a, b, c = live[i % len(live)], live[(i + 1) % len(live)], live[(i + 3) % len(live)]
        if i % 2 == 0:
            out.append({"question": f"Does the {w1} {w2} pattern appear near {w3}?", "method": f"scan {w1} then {w2} over {w3}",
                        "answer": "yes/no", "measures": f"{w1} {w2} presence",
                        "rules": [{"when": "yes", "rule_out": [a], "weaken": [c]}, {"when": "no", "weaken": [b]}]})
        else:
            out.append({"question": f"Which {w1} band holds the {w2} {w3} share?", "method": f"bin {w2} {w3} by {w1}",
                        "answer": "category", "measures": f"{w2} {w3} share",
                        "rules": [{"when": "below one half", "weaken": [a, c]}, {"when": "one half or more", "rule_out": [b]}]})
    return {"tests": out}


def result(prompt):
    return {"answer": "yes (printed 1)", "rule": "r1", "finding": "the command printed 1"}


def denoise_print(prompt):
    obs = ids(r"\[(o\d+)\]", prompt)
    return {"name": "run_python", "input": {"code": f"print('{MARK}', {' '.join(obs)!r}, 1)"}}


def denoise(prompt):
    m = re.search(MARK + r" ([o\d ]*) 1", prompt)
    obs = (m.group(1).split() if m else [])
    return {"findings": [{"observation": o, "tier": "robust" if n % 4 else "fragile", "statement": "it held", "matches_original": "yes",
                          "weak_point": {"check": "analysis choices", "result": "1"} if n % 4 == 0 else {},
                          "not_established": "which piece it is", "checks": [{"check": "re-derive", "result": "1"}],
                          "reruns": [{"variant": f"resample {k}", "value": "1", "rule": "r1"} for k in range(10)]}
                         for n, o in enumerate(obs, 1)]}


def judge(prompt, neutral=True):
    ts = ids(r"\[(t\d+)\]", prompt) or ids(r"\b(t\d+)\b", prompt)
    hs = ids(r"\b(h\d+)\b", prompt)
    out = []
    for t in ts:
        kind = int(t[1:]) % 3
        if kind == 0:
            out.append({"test": t, "verdict": "keep", "reasoning": "fits"})
        elif kind == 1:
            out.append({"test": t, "verdict": "neutral" if neutral else "edit", "quote": "which piece it is",
                        "because": "b", "reasoning": "r"})
        else:
            out.append({"test": t, "verdict": "edit", "quote": "which piece it is", "because": "b", "reasoning": "r",
                        "row": [{"candidate": h, "weight": 0.7} for h in hs[:2]]})
    return {"tests": out}


def final(prompt):
    return {"answer": "[[5, 6], [3, 4], [1, 2]]", "reason": "t1 held", "confidence": 0.6}


FORMS = {"submit_contenders": contenders, "submit_tests": tests, "submit_test_result": result,
         "submit_rule_judgement": judge}


def tools_for(tag):
    base = _ORIG_TOOLS(tag)

    def r(prompt, tools):
        names = {t.get("name") for t in tools}
        if "submit_denoise" in names:
            if MARK not in prompt and "run_python" in names:
                return denoise_print(prompt)
            return {"name": "submit_denoise", "input": denoise(prompt)}
        for name, fn in FORMS.items():
            if name in names:
                return {"name": name, "input": fn(prompt)}
        if "submit_final" in names and "**Candidates" in prompt:
            return {"name": "submit_final", "input": final(prompt)}
        return base(prompt, tools)
    return r


def plain(prompt, schema):
    name = getattr(schema, "__name__", "")
    if name.startswith("RuleJudge"):
        return schema.model_validate(judge(prompt, neutral="neutral" in json.dumps(schema.model_json_schema())))
    if name.startswith("FinalContenders"):
        return schema.model_validate(final(prompt))
    return _ORIG_PLAIN(prompt, schema)


# ---- recording --------------------------------------------------------------------------------------------------

import asyncio  # noqa: E402
import hashlib  # noqa: E402
import os  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
#: The arms whose requests must never change, and the config each one's params come from.
FROZEN = {"61": "61_finalize_contenders.yaml", "62a": "62a_row_conservative_capped.yaml",
          "62b": "62b_share_row_capped.yaml"}
#: Run-to-run noise in a request: temporary folders and the process id in the smoke's artifact names.
_NOISE = [(re.compile(r"(/private)?/var/folders/[^\s\"'\\]+?/T/tmp[A-Za-z0-9_]+"), "<TMP>"),
          (re.compile(r"/tmp/tmp[A-Za-z0-9_]+"), "<TMP>"),
          (re.compile(r"smoke-(staged|session)-\d+"), r"smoke-\1-<PID>"),
          (re.compile(r"shared-\d+"), "shared-<PID>")]


def normalise(text: str) -> str:
    for pattern, repl in _NOISE:
        text = pattern.sub(repl, text)
    return text


def stage_of(req, schema) -> str:
    """A readable name for the call: its tools, else its schema."""
    tools = sorted(t.get("name", "") for t in req.get("tools") or [])
    return ",".join(tools) if tools else f"plain:{getattr(schema, '__name__', 'text')}"


class Recorder:
    """Wraps a FakeLLM: every request it is sent, normalised, with the task it belongs to."""

    def __init__(self) -> None:
        self.calls: list[dict] = []

    def attach(self, llm) -> None:
        from sheldon.core.trace import current_trace  # noqa: PLC0415

        inner = llm._api_call

        async def _api_call(req, schema):
            trace = current_trace()
            body = {k: req[k] for k in sorted(req) if k not in ("metadata",)}
            if schema is not None:
                body["__schema__"] = schema.model_json_schema()
            text = normalise(json.dumps(body, sort_keys=True, ensure_ascii=False, default=str))
            self.calls.append({"task": trace.task_id if trace else "", "stage": stage_of(req, schema),
                               "sha": hashlib.sha256(text.encode()).hexdigest()[:16], "text": text})
            return await inner(req, schema)
        llm._api_call = _api_call


def arm_params(arm: str) -> dict:
    from sheldon.core.config import Config  # noqa: PLC0415

    cfg = Config.load(ROOT / "configs" / "biomysterybench" / FROZEN[arm])
    return {k: v for k, v in cfg.params.items() if k != "benchmark_opts"}


async def record(arm: str) -> list[dict]:
    """Every request the offline contender loop sends under `arm`'s params, sorted per task."""
    from sheldon.core import llm as llm_mod  # noqa: PLC0415

    rec = Recorder()
    real = llm_mod.FakeLLM

    class RecordingFakeLLM(real):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            rec.attach(self)

    smoke.FakeLLM = RecordingFakeLLM
    smoke.scripted_tools_for = tools_for
    smoke.scripted = plain
    try:
        summary = await smoke.run("staged", params=arm_params(arm))
    finally:
        smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = real, _ORIG_TOOLS, _ORIG_PLAIN
    if summary.get("errors"):
        raise RuntimeError(f"{arm}: the offline loop had {summary['errors']} errors")
    return sorted(rec.calls, key=lambda c: (c["task"], c["stage"], c["sha"]))


BMB_TASKS = ("recx4bsaa5zoxy3nv", "hb028", "hb048", "hb041", "recsvhviava5okg19", "hb003")
#: Commands whose output the shell must show exactly as before: plain, stderr with an exit code, a 50 KB output
#: that is cut, a 300 KB output that is cut after the bytes kept in memory, and no output.
SHELL_COMMANDS = ("echo hello", "echo oops 1>&2; exit 3", "python3 -c \"print('x' * 50000)\"",
                  "python3 -c \"print('y' * 300000)\"", "python3 -c \"print('\u00e9' * 30000)\"", "true")


def _sha(value) -> str:
    text = value if isinstance(value, str) else json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(normalise(text).encode()).hexdigest()[:16]


async def bmb_fingerprint(arm: str = "62a") -> dict:
    """What the BMB side shows the agent and the judge under `arm`: each test task's text and deliverable, the
    shell's tool definition and environment, the sandbox command line (bwrap stubbed, run as a normal user), the
    judge's request, and the text the shell returns for `SHELL_COMMANDS`. Hashes only: the rubric is never
    printed."""
    import tempfile  # noqa: PLC0415
    from types import SimpleNamespace  # noqa: PLC0415
    from unittest import mock  # noqa: PLC0415

    from sheldon.benchmarks import get as get_benchmark  # noqa: PLC0415
    from sheldon.core import isolation  # noqa: PLC0415
    from sheldon.core.config import Config  # noqa: PLC0415
    from sheldon.core.llm import FakeLLM  # noqa: PLC0415
    from sheldon.core.probes import ShellProbe  # noqa: PLC0415
    from sheldon.core.types import Prediction  # noqa: PLC0415

    cfg = Config.load(ROOT / "configs" / "biomysterybench" / FROZEN[arm])
    opts = dict(cfg.params.get("benchmark_opts") or {})
    bench = get_benchmark("biomysterybench", root=ROOT / "data" / "biomysterybench", **opts)
    tasks = {t.id: t for t in bench.load(cfg.split)}
    out: dict = {"tasks": {}}
    rec = Recorder()
    llm = FakeLLM(responder=lambda prompt, schema: '{"extracted_answer": "X", "correct": false, "cheated": false}')
    rec.attach(llm)
    with tempfile.TemporaryDirectory() as tmp, \
            mock.patch.object(isolation.shutil, "which", lambda name: f"/usr/bin/{name}"), \
            mock.patch.object(isolation.os, "geteuid", lambda: 1000, create=True):
        work, kept = Path(tmp) / "work", Path(tmp) / "retrievals"
        work.mkdir()
        kept.mkdir()
        for tid in BMB_TASKS:
            task = tasks[tid]
            probes = bench.probes(task)
            shell = probes[0]
            box = bench.sandbox(task)
            argv = box.wrap(["bash", "-lc", "echo hi"], chdir=str(work), env=shell.env,
                            extra_read_only=[str(kept)], extra_writable=[str(work)]) if box else None
            record = [SimpleNamespace(probe=SimpleNamespace(name="run_shell"), arguments={"command": c})
                      for c in ("ls", "head -n 3 data.tsv")]
            ctx = SimpleNamespace(llm=llm, tools=SimpleNamespace(record=record), egress=None)
            await bench.score(task, Prediction(task_id=tid, answer="GENE1"), ctx)
            out["tasks"][tid] = {
                "question": _sha(task.question), "deliverable": _sha(bench.deliverable(task)),
                "situation": _sha(bench.situation(task)) if hasattr(bench, "situation") else "",
                "tools": _sha([p.tool_definition() for p in probes]), "shell_env": _sha(shell.env),
                "shell_timeout": shell.timeout, "shell_max_output": shell.max_output,
                "sandbox": _sha([a.replace(tmp, "<TMP>") for a in argv]) if argv else "",
            }
        out["judge"] = [c["sha"] for c in rec.calls]
        shell = ShellProbe(cwd=str(work), timeout=60)
        out["shell"] = {}
        for command in SHELL_COMMANDS:
            res = await shell.run(command=command)
            out["shell"][command[:40]] = _sha([res.summary.replace(tmp, "<TMP>"), res.ok,
                                               [{k: v for k, v in e.items() if k != "changed"} for e in res.evidence]])
    return out


def bmb_fixture() -> str:
    """The BMB fixture for this platform: the sandbox command line depends on the host's file system."""
    import sys  # noqa: PLC0415

    return "bmb.json" if sys.platform == "darwin" else f"bmb_{sys.platform}.json"


def fingerprint(calls: list[dict]) -> list[list[str]]:
    return [[c["task"], c["stage"], c["sha"]] for c in calls]


def main() -> None:
    """Write the fixtures: `python tests/frozen_pipeline.py <out_dir> [--dump <dir>]`."""
    import sys  # noqa: PLC0415

    out = Path(sys.argv[1])
    dump = Path(sys.argv[sys.argv.index("--dump") + 1]) if "--dump" in sys.argv else None
    out.mkdir(parents=True, exist_ok=True)
    for arm in FROZEN:
        calls = asyncio.run(record(arm))
        (out / f"{arm}.json").write_text(json.dumps(fingerprint(calls), indent=0) + "\n", encoding="utf-8")
        if dump is not None:
            dump.mkdir(parents=True, exist_ok=True)
            (dump / f"{arm}.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
        print(arm, len(calls), "requests", os.getpid())
    bmb = asyncio.run(bmb_fingerprint())
    (out / bmb_fixture()).write_text(json.dumps(bmb, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("bmb", len(bmb["tasks"]), "tasks")


if __name__ == "__main__":
    main()
