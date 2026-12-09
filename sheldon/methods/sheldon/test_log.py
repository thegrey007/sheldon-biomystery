"""`test_log: true`: the test writer reads a plain record of the tests in place of the whole history.

Each test that ran gets one entry, written by code from the runner's form: its question, method, answer, what the
runner found (`AtomicTest.finding`, cut at `test_log_chars`, 800) and whether the independent recheck held (the
denoise tier: robust = yes; fragile, artifact or unconfirmed = no). Nothing else: no rules or which one fired, no
pieces ruled out or weakened, no tier word, no judge, no chances and no verdict on any piece. The writer then sees
the task, the live pieces by name only (`State.render_pieces(bare=True)`) and this log; the "Tests already run" and
"Observations" blocks are not rendered. The log is also saved as `test_log.md` in the working directory and copied
to `runs/<run>/test_log/<task>/`. Finalize, the rule judge, denoise and the runners are unchanged; the runners stay
blind and do not read it. Off, nothing here runs and no prompt changes.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

FILE = "test_log.md"
HEAD = ("Every test run so far: its question, method, answer, what the runner found, and whether an independent "
        "recheck held.")


def on(run: Any) -> bool:
    return bool(run.param("test_log", False))


def held(tier: str) -> str:
    if not tier:
        return "not checked"
    return "yes" if tier == "robust" else "no"


def _cut(text: str, chars: int) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= chars else f"{text[:chars].rstrip()} [... cut]"


def render(state: Any, chars: int = 800) -> str:
    """One entry per test that ran (done or unclear), in the order they were written."""
    out = []
    for t in state.atests.values():
        if t.status not in ("done", "unclear"):
            continue
        o = state.observations.get(t.observation) if t.observation else None
        answer = "unclear" if t.status == "unclear" else (t.answer or "?")
        found = _cut(t.finding, chars) or "(nothing reported)"
        out.append(f"- [{t.id}] round {t.round} · {t.question}\n  method: {t.method}\n  answer: {answer}\n"
                   f"  found: {found}\n  recheck held: {held(getattr(o, 'tier', '') or '')}")
    return "\n".join(out) or "(no tests run yet)"


def text(run: Any) -> str:
    return render(run.state, int(run.param("test_log_chars", 800)))


def save(run: Any, body: str) -> None:
    """Write `test_log.md` in the working directory and copy it into the run folder (the workspace is cleaned
    after scoring)."""
    ws = run.workspace() if callable(getattr(run, "workspace", None)) else None
    if not ws:
        return
    src = Path(ws) / FILE
    src.write_text(f"# Test log\n\n{HEAD}\n\n{body}\n", encoding="utf-8")
    record = getattr(getattr(run.ctx, "tools", None), "record_dir", None)
    if record is not None:
        dest = Path(record).parent.parent / "test_log" / str(run.task.id)
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest / FILE)
    run.ctx.trace.log("test_log.saved", round=run.round, chars=len(body),
                      tests=sum(1 for t in run.state.atests.values() if t.status in ("done", "unclear")))
