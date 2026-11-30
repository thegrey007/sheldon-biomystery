"""`assumptions: true`: every hypothesis carries the premises it rests on.

An assumption is not evidence. It is what has to be true for the evidence to
mean what a hypothesis says: a premise about how the experiment was set up, or
about what kind of signal marks the answer. Left unstated, a premise like that
decides the answer and is never checked. Written down, it can be.

No prompt text here gives a worked example from any domain: examples leak
into the answers of the tasks under test.

What the switch changes, and nothing else:

    explore             each hypothesis lists its assumptions; one that another
                        hypothesis already names is reused by id, so a premise
                        every claim shares is one entry marked as shared
    candidate analysis  checks untested assumptions (holds / fails / unclear)
    comparative ...     and observations name the assumptions their reading
                        rests on (`rests_on`)
    exploit             a refinement lists the assumptions that change
    every stage         sees each hypothesis's assumptions with their status,
                        and the run's ledger of them, with a line on what to do

The schemas are the stage's own with fields added (`augment`), all optional,
so a reply that leaves them out still parses. Off, nothing here runs.
"""

from __future__ import annotations

import re
from dataclasses import replace
from typing import Any, Literal, get_args, get_origin

from pydantic import BaseModel, Field, create_model

from sheldon.core.probes import Retrieval
from sheldon.methods.stage import Prompt, submit_tool

#: Most assumptions one hypothesis carries; more is a list of worries, not premises.
MAX_PER_HYPOTHESIS = 6

ASSUMPTIONS_FIELD = (
    "The premises this claim rests on that the data has not yet shown, one per item, each stated "
    "so a command or query could check it: about how the experiment or data was set up, about the "
    "method (what kind of signal this claim takes to mark the answer), or about the subject matter. "
    "Reuse an existing assumption's id (a1, a2, ...) when it is the same premise, including one other "
    "hypotheses share. For a revision or refinement, list only the premises that change; the "
    "rest carry over."
)
RESTS_ON_FIELD = (
    "Ids of the assumptions (a1, a2, ...) that this reading of the evidence depends on: if one "
    "of them is false, the observation no longer bears on the hypothesis the way the verdict says. "
    "Empty if it depends on none."
)


class AssumptionCheck(BaseModel):
    assumption: str = Field(default="", description="The assumption's id (a1, a2, ...)")
    status: Literal["holds", "fails", "unclear"] = Field(
        default="unclear", description="holds: the data shows it; fails: the data contradicts it; "
        "unclear: checked, and the data does not settle it")
    why: str = Field(default="", description="What the check found, with the numbers")
    sources: list[str] = Field(default_factory=list, description="Retrieval ids it rests on")


CHECKS_FIELD = (
    "Every assumption you checked in this call: its id, whether it holds, fails or is unclear, "
    "what the check found, and the retrieval ids. Check untested ones first, and ones several "
    "hypotheses share before ones only one does."
)


def enabled(run: Any) -> bool:
    return bool(run.param("assumptions", False))


def configure(run: Any) -> None:
    run.state.assume_on = enabled(run)
    if run.state.assume_on:
        run.ctx.trace.log("assumptions.on")


# -- schemas -------------------------------------------------------------------

_AUGMENTED: dict[type[BaseModel], type[BaseModel]] = {}


def _list_item(annotation: Any) -> type[BaseModel] | None:
    if get_origin(annotation) is list:
        args = get_args(annotation)
        if args and isinstance(args[0], type) and issubclass(args[0], BaseModel):
            return args[0]
    return None


def augment(model: type[BaseModel]) -> type[BaseModel]:
    """`model` with the assumption fields added wherever they belong:

    - a claim (`statement` and `rationale`) gets `assumptions`
    - an observation with verdicts gets `rests_on`
    - an answer that files such observations gets `assumption_checks`
    - every list of models inside is augmented the same way

    The same model in, the same class out, so a schema compares equal across
    calls. A model with nothing to add is returned as it is."""
    if model in _AUGMENTED:
        return _AUGMENTED[model]
    fields = model.model_fields
    extra: dict[str, Any] = {}
    files_observations = False
    for name, f in fields.items():
        item = _list_item(f.annotation)
        if item is None:
            continue
        new_item = augment(item)
        if name == "observations" and "verdicts" in item.model_fields:
            files_observations = True
        if new_item is not item:
            extra[name] = (list[new_item], Field(default_factory=list, description=f.description))
    if "statement" in fields and "rationale" in fields and "assumptions" not in fields:
        extra["assumptions"] = (list[str], Field(default_factory=list, description=ASSUMPTIONS_FIELD))
    if "verdicts" in fields and "rests_on" not in fields:
        extra["rests_on"] = (list[str], Field(default_factory=list, description=RESTS_ON_FIELD))
    if files_observations and "assumption_checks" not in fields:
        extra["assumption_checks"] = (list[AssumptionCheck],
                                      Field(default_factory=list, description=CHECKS_FIELD))
    out = create_model(f"{model.__name__}WithAssumptions", __base__=model, **extra) if extra else model
    if out.__doc__ is None and model.__doc__:
        out.__doc__ = model.__doc__
    _AUGMENTED[model] = out
    return out


# -- what each stage is told -----------------------------------------------------

_HEAD = (
    "## Assumptions\n\n"
    "Each hypothesis lists the premises it rests on (a1, a2, ...). An assumption is not evidence: "
    "it is what has to be true for the evidence to mean what the hypothesis says. A premise every "
    "hypothesis shares can be the one that is wrong."
)

_STAGE = {
    "explore": (
        "For every hypothesis you propose, list in `assumptions` the premises it needs that the data "
        "has not shown, each stated so a command could check it. Include premises it shares with the "
        "other hypotheses (reuse their ids), especially premises about how the experiment or data was "
        "set up, and premises about the method: what kind of signal the hypothesis takes to mark the "
        "answer."
    ),
    "select": (
        "Prefer hypotheses with untested assumptions, and choices whose tests would settle an "
        "assumption several hypotheses share."
    ),
    "candidate_analysis": (
        "Check the hypotheses' untested assumptions, shared ones first, and report each check in "
        "`assumption_checks`. In each observation, list in `rests_on` the assumptions its reading "
        "depends on. Evidence that rests on a failed assumption no longer counts for the hypothesis."
    ),
    "comparative_analysis": (
        "Find an assumption the leading hypothesis needs and its rivals do not, or one they all share "
        "that nobody has checked, and test it; report it in `assumption_checks`. An observation whose "
        "reading rests on an untested or failed assumption does not separate the hypotheses."
    ),
    "exploit": (
        "A hypothesis with a failed assumption is repaired, refined to drop it, or shelved, citing "
        "the assumption. Do not keep a hypothesis on evidence that rests on a failed assumption. When "
        "you refine, list the new claim's changed assumptions."
    ),
    "finalize": (
        "Weigh each candidate answer by its assumptions: prefer the one whose assumptions were checked "
        "and hold over one whose support rests on untested or failed assumptions. If a shared "
        "assumption failed, reconsider every answer that rested on it."
    ),
}


def stage_of(tag: str) -> str:
    return tag.split(".")[0]


def block(run: Any, tag: str) -> str:
    """The text added to a stage's prompt: what to do, then the ledger."""
    stage = stage_of(tag)
    if stage not in _STAGE:
        return ""
    ledger = run.state.render_assumptions()
    return f"{_HEAD}\n\n{_STAGE[stage]}\n\n**Ledger**\n\n{ledger}"


def adapt(run: Any, step: Any) -> Any:
    """The step with the assumption fields in its schema and submit tool.
    Unchanged when the switch is off or the stage files nothing they touch."""
    if not run.state.assume_on:
        return step
    schema = augment(step.schema)
    if schema is step.schema:
        return step
    tool = submit_tool(step.tool["name"], step.tool.get("description", ""), schema)
    return replace(step, schema=schema, tool=tool)


def extend(run: Any, tag: str, prompt: Prompt) -> Prompt:
    if not run.state.assume_on:
        return prompt
    extra = block(run, tag)
    return Prompt(system=prompt.system, user=f"{prompt.user}\n\n{extra}") if extra else prompt


# -- filing ----------------------------------------------------------------------

_ID = re.compile(r"^\[?(a\d+)\]?\s*[:.\-)]?\s*", re.I)


def link(run: Any, h: Any, items: list[str] | None) -> list[str]:
    """Attach `items` to `h`: an existing id is reused, new text is filed (a
    repeat of a premise already held folds into it). Returns the ids added."""
    s = run.state
    if not s.assume_on or h is None:
        return []
    added = []
    for raw in items or []:
        text = str(raw or "").strip()
        if not text:
            continue
        m = _ID.match(text)
        ref = m.group(1).lower() if m else ""
        a = s.assumptions.get(ref) if ref else None
        if a is None:
            a = s.assume(_ID.sub("", text, count=1).strip() if ref else text, run.round)
        if a is None:
            continue
        if a.id not in h.assumptions and len(h.assumptions) < MAX_PER_HYPOTHESIS:
            h.assumptions.append(a.id)
            added.append(a.id)
    if added:
        run.ctx.trace.log("assumption.link", round=run.round, hypothesis=h.id, added=added,
                          texts={aid: s.assumptions[aid].text for aid in added})
    return added


def rests_on(run: Any, draft: Any) -> list[str]:
    """The known assumption ids an observation draft names."""
    s = run.state
    if not s.assume_on:
        return []
    out = []
    for raw in getattr(draft, "rests_on", None) or []:
        m = _ID.match(str(raw or "").strip())
        aid = m.group(1).lower() if m else ""
        if aid in s.assumptions and aid not in out:
            out.append(aid)
    return out


def file_checks(run: Any, checks: list[Any] | None, retrievals: list[Retrieval], origin: str) -> list[str]:
    s = run.state
    if not s.assume_on:
        return []
    own = [r.id for r in retrievals]
    done = []
    for c in checks or []:
        m = _ID.match(str(getattr(c, "assumption", "") or "").strip())
        aid = m.group(1).lower() if m else ""
        if aid not in s.assumptions:
            continue
        sources = [x for x in (getattr(c, "sources", None) or []) if str(x).strip()] or own
        s.check_assumption(aid, c.status, c.why, sources, run.round, origin)
        done.append(f"{aid}:{c.status}")
    if done:
        run.ctx.trace.log("assumption.check", round=run.round, origin=origin, checks=done)
    return done
