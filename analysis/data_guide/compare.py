"""62a vs config 70b (62a + data guide) and 71 (70b until 10 or fewer live): score and how runners spend their commands, per task.

Reads the run folders only (traces, scores, predictions, data_guide/) and writes `compare.json` next to this file.
The API run keeps each call's messages in its `llm` trace events; the CLI run keeps one transcript per call
(`traces/<task>.claude.<tag>.<hash>.jsonl`). Scores are read as numbers only: no rubric or judge text is copied.

    python analysis/data_guide/compare.py [<62a run> <70 run>]
"""

from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = {"62a": "runs/biomysterybench__sheldon__full__bmb-e-atests-final-a__1e1e37bff6",
        "70b": "runs/biomysterybench__sheldon__full__bmb-e-guide-strict-cli__5692149b5c",
        "71": "runs/biomysterybench__sheldon__full__bmb-e-guide-until10-cli__9a0f085030"}
TASKS = ("hb048", "hb028", "recx4bsaa5zoxy3nv", "hb041", "recsvhviava5okg19", "hb003")
#: a command that only looks at a file again: ls / head / wc / file / cat|head / zcat|head, nothing else
ORIENT = re.compile(r"^\s*(cd [^;&]*[;&]+\s*)?(ls|head|wc|file|du|find|(z?cat [^|]*\|\s*head))\b")
GUIDE = re.compile(r"data_guide")
#: a lookup in an annotation source or an external database
LOOKUP = re.compile(r"gene_info|\.gtf|\.gff|biomart|mygene|eutils|esummary|rest\.ensembl|uniprot\.org/|curl |wget ",
                    re.I)


def _lines(path):
    """The JSON lines of a file that may still be written to: a partial or blank line is skipped."""
    for line in open(path):
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return "".join(b.get("text", "") for b in content if isinstance(b, dict))


def api_calls(run: Path, task: str) -> dict[str, dict]:
    """tag -> {commands, prompt}: the last call of each tag holds every command of that stage."""
    last: dict[str, dict] = {}
    for e in _lines(run / "traces" / f"{task}.jsonl"):
        if e.get("kind") == "llm" and e.get("tag"):
            last[e["tag"]] = e
    out = {}
    for tag, e in last.items():
        msgs = e.get("messages") or []
        cmds = [str((b.get("input") or {}).get("command", "")) for m in msgs if isinstance(m.get("content"), list)
                for b in m["content"] if isinstance(b, dict) and b.get("type") == "tool_use"]
        prompt = _text(msgs[0]["content"]) if msgs else ""
        out[tag] = {"commands": cmds, "prompt": prompt}
    return out


def cli_calls(run: Path, task: str) -> dict[str, dict]:
    out = {}
    for f in sorted(glob.glob(str(run / "traces" / f"{task}.claude.*.jsonl"))):
        tag = Path(f).name[len(task) + len(".claude."):].rsplit(".", 2)[0]
        cmds, prompt = [], ""
        for e in _lines(f):
            if e.get("type") == "assistant":
                cmds += [str((b.get("input") or {}).get("command", "")) for b in e["message"]["content"]
                         if b.get("type") == "tool_use" and b.get("name", "").endswith("run_shell")]
            elif e.get("type") == "user" and not prompt:
                c = e.get("message", {}).get("content")
                prompt = _text(c) if not (isinstance(c, list) and c and c[0].get("type") == "tool_result") else ""
        key = tag
        while key in out:  # a stage asked more than once in a round keeps every call
            key += "+"
        out[key] = {"commands": cmds, "prompt": prompt}
    return out


def score(run: Path, task: str) -> float | None:
    f = run / "scores.jsonl"
    if not f.exists():
        return None
    for d in _lines(f):
        if d.get("task_id") == task:
            return float(d.get("score") or 0.0)
    return None


def task_row(arm: str, run: Path, task: str) -> dict:
    if not (run / "traces" / f"{task}.jsonl").exists():
        return {"arm": arm, "task": task, "status": "not run"}
    cli = bool(glob.glob(str(run / "traces" / f"{task}.claude.*.jsonl")))
    calls = cli_calls(run, task) if cli else api_calls(run, task)
    runners = {t: c for t, c in calls.items() if t.startswith("test_run")}
    cmds = [x for c in runners.values() for x in c["commands"]]
    writer = [c["prompt"] for t, c in calls.items() if t.startswith("tests")]
    guide = run / "data_guide" / task / "data_guide.md"
    return {
        "arm": arm, "task": task, "status": "scored" if score(run, task) is not None else "running",
        "score": score(run, task),
        "runners": len(runners), "commands": len(cmds),
        "per_runner": round(len(cmds) / len(runners), 2) if runners else None,
        "orient": sum(bool(ORIENT.search(x)) and not GUIDE.search(x) for x in cmds),
        "orient_share": round(sum(bool(ORIENT.search(x)) and not GUIDE.search(x) for x in cmds) / len(cmds), 3)
        if cmds else None,
        "lookups": sum(bool(LOOKUP.search(x)) for x in cmds),
        "runners_with_lookup": sum(any(LOOKUP.search(x) for x in c["commands"]) for c in runners.values()),
        "runners_reading_guide": sum(any(GUIDE.search(x) for x in c["commands"]) for c in runners.values()),
        "writer_prompt_last": len(writer[-1]) if writer else None,
        "list_commands": len(calls.get("contenders", {}).get("commands", [])),
        "guide_chars": guide.stat().st_size if guide.exists() else None,
        "guide_lookups": (run / "data_guide" / task / "data_guide_lookups.tsv").exists(),
    }


def main() -> None:
    runs = dict(zip(RUNS, sys.argv[1:], strict=False)) if len(sys.argv) >= 3 else RUNS
    rows = [task_row(arm, ROOT / path, t) for arm, path in runs.items() for t in TASKS]
    summary = {}
    for arm, path in runs.items():
        s = ROOT / path / "summary.json"
        summary[arm] = json.loads(s.read_text()) if s.exists() else None
    out = Path(__file__).parent / "compare.json"
    out.write_text(json.dumps({"runs": runs, "rows": rows, "summary": {
        a: ({k: v for k, v in s.items() if k in ("score", "cost_usd", "cost_per_task", "wall_s", "mean_rounds", "n")}
            if s else None) for a, s in summary.items()}}, indent=1))
    for r in rows:
        print({k: v for k, v in r.items() if k not in ("arm",)} | {"arm": r["arm"]})


if __name__ == "__main__":
    main()
