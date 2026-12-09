"""`data_guide: true`: a guide to the task's data, written once before the first list.

After plan and before the round-1 list step, one call with shell tools opens every data file, works out what each
holds and how to get from one file to another, does the lookups that translate names or identifiers between files,
and saves it all as `data_guide.md` in the working directory (a long translation as `data_guide_lookups.tsv` next to
it). It is told not to answer, rank or single out anything, and it runs before any piece exists, so it cannot favour
one; that is why blind runners may see it.

Every later stage that reads the data is told about the guide: a block goes right after the task text (`extend`,
called from `run.staged` for every stage). The writer, runners, runner setup, denoise check and list step get the
path and the guide's summary; finalize the same with its own wording; the rule judge, which has no tools, the guide's
text inline, at most `data_guide_chars` (8000). Off, nothing here runs and no prompt changes.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

from sheldon.core.types import Usage
from sheldon.methods.sheldon.schemas import SUBMIT_DATA_GUIDE, DataGuideOut
from sheldon.methods.stage import Prompt

GUIDE = "data_guide.md"
LOOKUPS = "data_guide_lookups.tsv"

_WRITER = ("A guide to this task's data was saved as `data_guide.md` in the working directory{note}. It says what "
           "each file contains, how the files relate and which lookups were already done. Read it thoroughly so you "
           "know how the data is laid out and how the files link, and use it when you decide on the tests.")
_JUDGE = ("This guide to the task's data was written before any test ran. It says what each file contains, how the "
          "files relate and which lookups were already done. Read it thoroughly and use it to make sense of the "
          "tests.")
_FINAL = ("A guide to this task's data is saved as `data_guide.md` in the working directory{note}. It says what each "
          "file contains and what it can be used for, how to get from one file to another, and the translations "
          "between names and identifiers that were already looked up. When you need to look something up or check a "
          "value, go there first: read it before opening the data files or fetching anything.")
_RUNNER = ("A guide to this task's data is saved as `data_guide.md` in the working directory{note}. It says what each "
           "file contains, how the files relate and which lookups were already done. Read it before opening the data "
           "files, and use its lookups instead of looking things up again.")

#: `data_guide_no_answer`: words a guide has no reason to use unless it says what the answer is or could be
OPINION = re.compile(r"\banswers?\b|\bimplied by\b|\bcandidates?\b|\bthe (culprit|solution)\b|"
                     r"\b(most|more|very) (likely|plausible|probable)\b", re.I)

#: stage (the tag's first part) -> the block it gets
_STAGES = {"tests": _WRITER, "rule_judge": _JUDGE, "finalize": _FINAL, "test_run": _RUNNER,
           "runner_setup": _RUNNER, "denoise": _RUNNER, "contenders": _RUNNER}


def on(run: Any) -> bool:
    return bool(run.param("data_guide", False))


def _ws(run: Any) -> Path | None:
    ws = run.workspace()
    return Path(ws) if ws else None


def _resolve(run: Any, name: str) -> Path | None:
    ws = _ws(run)
    name = str(name).strip().replace("$SHELDON_WORKSPACE/", "").replace("${SHELDON_WORKSPACE}/", "")
    if not name:
        return None
    p = Path(name)
    if p.is_absolute() or ws is None:
        return p if p.is_absolute() else None
    if ws.name in p.parts:  # `workspace/<task dir>/x.tsv`: the part after the workspace's own folder
        p = Path(*p.parts[p.parts.index(ws.name) + 1:]) if p.parts[-1] != ws.name else Path(".")
    return ws / p


def no_answer(run: Any) -> bool:
    return bool(run.param("data_guide_no_answer", False))


def opinions(text: str) -> list[str]:
    """The lines (and summary sentences) of `text` that use an answer word (`OPINION`)."""
    parts = [x.strip() for line in text.splitlines() for x in re.split(r"(?<=[.;])\s+", line)]
    return [x for x in parts if x and OPINION.search(x)]


def _strip(text: str) -> str:
    """`text` without its sentences that use an answer word; a line left empty is dropped."""
    out = []
    for line in text.splitlines():
        kept = [x for x in re.split(r"(?<=[.;])\s+", line) if not OPINION.search(x)]
        if line.strip() and not "".join(kept).strip():
            continue
        out.append(" ".join(kept) if len(kept) != len(re.split(r"(?<=[.;])\s+", line)) else line)
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def _need(run: Any) -> Any:
    """The hand-in check: the guide is saved and not empty, and every file the form lists exists; under
    `data_guide_no_answer`, neither the guide nor the summary says what the answer is or could be. Sent back once."""
    sent: list[str] = []

    def check(out: Any) -> str | None:
        ws = _ws(run)
        if sent or ws is None:
            return None
        problems = []
        guide = ws / GUIDE
        if not guide.is_file() or not guide.read_text(encoding="utf-8", errors="replace").strip():
            problems.append(f"`{GUIDE}` is not saved in the working directory, or it is empty")
        missing = [f for f in getattr(out, "files", []) or []
                   if str(f).strip() and not ((p := _resolve(run, f)) is not None and p.exists())]
        if missing:
            problems.append(f"these files listed in `files` do not exist: {', '.join(missing)}")
        if no_answer(run):
            text = guide.read_text(encoding="utf-8", errors="replace") if guide.is_file() else ""
            said = opinions(f"{getattr(out, 'summary', '')}\n{text}")
            if said:
                quoted = "; ".join(f"\"{x[:160]}\"" for x in said[:4])
                problems.append("the guide must never give the answer or an opinion of what it could be, and must "
                                f"not discuss candidates, but it says: {quoted}. Remove these from the guide and the "
                                "summary, and describe only the data")
        if not problems:
            return None
        sent.append("sent")
        run.ctx.trace.log("data_guide.missing", problems=problems)
        return "; ".join(problems) + f". Save the guide as described, then call {SUBMIT_DATA_GUIDE['name']} again."
    return check


def step(run: Any) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415 - run imports this module

    return Step("data_guide", dict(situation=run.situation()), DataGuideOut, SUBMIT_DATA_GUIDE, "data_guide",
                steps=int(run.param("data_guide_probe_calls", 25)), require=_need(run))


def _keep(run: Any) -> str:
    """Copy the guide and its table into the run folder (`data_guide/<task>/`): the workspace is cleaned after
    scoring."""
    tools = getattr(run.ctx, "tools", None)
    record = getattr(tools, "record_dir", None)
    ws = _ws(run)
    if record is None or ws is None:
        return ""
    dest = Path(record).parent.parent / "data_guide" / str(run.task.id)
    saved = []
    for name in (GUIDE, LOOKUPS):
        src = ws / name
        if src.is_file():
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest / name)
            saved.append(name)
    return str(dest) if saved else ""


def apply(run: Any, out: DataGuideOut | None) -> None:
    out = out or DataGuideOut()
    ws = _ws(run)
    guide = ws / GUIDE if ws else None
    text = guide.read_text(encoding="utf-8", errors="replace") if guide is not None and guide.is_file() else ""
    if no_answer(run):  # still there after the send-back: no later step sees it
        said = opinions(f"{out.summary}\n{text}")
        if said:
            out = out.model_copy(update={"summary": _strip(out.summary).strip()})
            text = _strip(text)
            if guide is not None and guide.is_file():
                guide.write_text(text, encoding="utf-8")
            run.ctx.trace.log("data_guide.opinion_removed", lines=[x[:300] for x in said])
    lookups = bool(ws and (ws / LOOKUPS).is_file())
    run.state.data_guide = {"summary": out.summary.strip(), "text": text, "lookups": lookups,
                            "files": [str(f) for f in out.files], "round": run.round}
    kept = _keep(run)
    run.ctx.trace.log("data_guide.done", chars=len(text), summary_chars=len(out.summary.strip()), lookups=lookups,
                      files=[str(f) for f in out.files], kept=kept)


async def write(run: Any) -> Usage:
    from sheldon.methods.sheldon.run import staged  # noqa: PLC0415

    asked = await staged(run, step(run))
    apply(run, asked.parsed)
    return asked.usage


def due(run: Any) -> bool:
    return on(run) and not run.state.data_guide


def block(run: Any, tag: str) -> str:
    g = getattr(run.state, "data_guide", None) or {}
    head = _STAGES.get(tag.split(".")[0])
    if not on(run) or head is None or not (g.get("summary") or g.get("text")):
        return ""
    if head is _JUDGE:
        text, cap = g.get("text", "").strip() or g.get("summary", "").strip(), int(run.param("data_guide_chars", 8000))
        if len(text) > cap:
            text = f"{text[:cap]}\n[... the guide is cut here; {len(text) - cap} more characters in `{GUIDE}`]"
        return f"**Data guide**\n\n{head}\n\n{text}"
    note = f" (with a lookup table in `{LOOKUPS}`)" if g.get("lookups") else ""
    summary = g.get("summary", "").strip()
    return f"**Data guide**\n\n{head.format(note=note)}" + (f"\n\n{summary}" if summary else "")


def extend(run: Any, tag: str, prompt: Prompt) -> Prompt:
    """Put the stage's guide block right after the task text (the plan's situation, or the task as stated)."""
    extra = block(run, tag)
    if not extra:
        return prompt
    user = prompt.user
    for text in (run.situation(), run.task.question):
        i = user.find(text) if text else -1
        if i >= 0:
            j = i + len(text)
            return Prompt(system=prompt.system, user=f"{user[:j]}\n\n{extra}{user[j:]}")
    return Prompt(system=prompt.system, user=f"{extra}\n\n{user}")
