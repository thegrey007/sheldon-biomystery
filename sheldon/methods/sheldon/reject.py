"""`reject: true`: a claim the robust findings refute is rejected, not parked.

Shelved means set aside: explore may revive it, and the closing call reads it
in one list with the live hypotheses, best first. A run whose answer-shaped
claims were all refuted could still answer from one of them (recx4: SRSF1,
shelved behind a refinement whose parts were refuted, answered against the
live leader that said the SRSF1 clue was noise).

With the switch on:

- exploit has a `reject` decision with `refuted_by`, the ids of the robust
  findings that refute the claim. Only ids of robust observations are kept;
  with none left the decision is a plain shelve (`reject.unsupported`).
- under `exploit_split`, a refuted part whose `why` cites a robust finding is
  rejected rather than shelved.
- a rejected hypothesis is shelved with the mark (`Hypothesis.rejected`); a
  parent shelved behind refinements or parts that are all rejected counts as
  rejected too (`State.closed`). Neither is offered to explore to revive.
- the closing call reads the hypotheses in four groups: live best first, not
  yet tested, shelved with why (followed down the refinements, `shelf_story`),
  and rejected.

Off, nothing here runs and no prompt changes. Needs `denoise: true` (robust
findings are what a rejection cites); not with `observations: attached` or
`finalize: evidence`, whose hypotheses are deliberately shown in no order.
"""

from __future__ import annotations

import re
from typing import Any, Literal, get_args

from pydantic import BaseModel, Field

from sheldon.methods.stage import Prompt, submit_tool

REFUTED_BY_FIELD = "reject only: the ids of the robust findings that refute the claim."

_STAGE = {
    "explore": "Rejected hypotheses cannot be revived.",
    "exploit": (
        "Use `reject` for a claim that robust findings refute, and list their ids in `refuted_by`. "
        "Reject only what they refute: if they refute part of a claim, refine or split it as above, "
        "and reject only that part. In a split, a refuted part whose `why` cites a robust finding is "
        "rejected. Use `shelve` for a claim set aside for any other reason, such as no robust finding "
        "yet or a stronger rival. A rejected claim is not brought back; if later findings call for it, "
        "propose a new claim, which has to earn its support again."
    ),
    "finalize": (
        "The hypotheses are listed in four groups: live, not yet tested, shelved and rejected. A rejected "
        "hypothesis was refuted by the robust findings named with it; a shelved hypothesis whose "
        "refinements or parts were all rejected is listed as rejected. Do not answer from a rejected "
        "hypothesis unless you can name a robust finding that overturns the findings that refuted it. "
        "A shelved hypothesis was set aside, not refuted: read why before you answer from it."
    ),
}


def enabled(run: Any) -> bool:
    return bool(run.param("reject", False))


def configure(run: Any) -> None:
    on = enabled(run)
    if on and not run.param("denoise", False):
        raise ValueError("sheldon: reject cites robust findings; it needs denoise: true")
    if on and run.state.attached:
        raise ValueError("sheldon: reject does not run with observations: attached")
    if on and str(run.param("finalize", "ranked")) == "evidence":
        raise ValueError("sheldon: reject groups the hypotheses for finalize; "
                         "it does not run with finalize: evidence")
    run.state.reject_on = on
    if on:
        run.ctx.trace.log("reject.on")


# -- the exploit decision ---------------------------------------------------------

_AUGMENTED: dict[type[BaseModel], type[BaseModel]] = {}


def augment(model: type[BaseModel]) -> type[BaseModel]:
    """`model` with `reject` among the choices of every revise decision (an
    `op` field offering `shelve`) and `refuted_by` beside it; lists of models
    inside augmented the same way. A model with nothing to add comes back as
    it is."""
    from pydantic import create_model  # noqa: PLC0415

    from sheldon.methods.sheldon.predictions import _list_item  # noqa: PLC0415

    if model in _AUGMENTED:
        return _AUGMENTED[model]
    fields = model.model_fields
    extra: dict[str, Any] = {}
    for name, f in fields.items():
        item = _list_item(f.annotation)
        if item is None:
            continue
        new_item = augment(item)
        if new_item is not item:
            extra[name] = (list[new_item], Field(default_factory=list, description=f.description))
    op = fields.get("op")
    choices = get_args(op.annotation) if op is not None else ()
    if "shelve" in choices and "reject" not in choices:
        extra["op"] = (Literal[(*choices, "reject")], Field(default=op.default, description=op.description))
        extra["refuted_by"] = (list[str], Field(default_factory=list, description=REFUTED_BY_FIELD))
    out = create_model(f"{model.__name__}WithReject", __base__=model, **extra) if extra else model
    if out.__doc__ is None and model.__doc__:
        out.__doc__ = model.__doc__
    _AUGMENTED[model] = out
    return out


def adapt(run: Any, step: Any) -> Any:
    from dataclasses import replace  # noqa: PLC0415

    if not getattr(run.state, "reject_on", False):
        return step
    schema = augment(step.schema)
    if schema is step.schema:
        return step
    tool = submit_tool(step.tool["name"], step.tool.get("description", ""), schema)
    return replace(step, schema=schema, tool=tool)


def robust(state: Any, ids: list[str]) -> list[str]:
    """The ids among `ids` that name a robust observation, each once, in order."""
    out: list[str] = []
    for i in ids or []:
        o = state.observations.get(str(i).strip())
        if o is not None and o.tier == "robust" and o.id not in out:
            out.append(o.id)
    return out


_OBS_ID = re.compile(r"\bo\d+\b")


def cited(state: Any, text: str) -> list[str]:
    """The robust observations `text` names by id."""
    return robust(state, _OBS_ID.findall(text or ""))


# -- what the stages are told -------------------------------------------------------


def extend(run: Any, tag: str, prompt: Prompt) -> Prompt:
    if not getattr(run.state, "reject_on", False):
        return prompt
    stage = tag.split(".")[0]
    if stage not in _STAGE or (stage == "finalize" and str(run.param("finalize", "ranked")) == "contenders"):
        return prompt
    return Prompt(system=prompt.system, user=f"{prompt.user}\n\n{_STAGE[stage]}")


def render_final(state: Any) -> str:
    """The hypotheses for the closing call, in four groups."""
    from sheldon.methods.sheldon.state import PENDING, SHELVED  # noqa: PLC0415

    ranked = state.ranked()
    order = {h.id: i for i, h in enumerate(ranked)}
    every = sorted(state.hypotheses.values(), key=lambda h: (order.get(h.id, len(order)), h.born))
    live = [h for h in ranked if h.status != SHELVED]
    untested = [h for h in state.hypotheses.values() if h.status == PENDING and h.id not in order]
    closed = [h for h in every if h.status == SHELVED and state.closed(h.id)]
    shelved = [h for h in every if h.status == SHELVED and not state.closed(h.id)]

    def with_story(h: Any) -> str:
        story = state.shelf_story(h.id)
        line = state.render_hypothesis(h)
        return line + (f"\n  - why: {story}" if story and story != h.reason else "")

    groups = [
        ("Live hypotheses, best first", [state.render_hypothesis(h) for h in live]),
        ("Not yet tested", [state.render_hypothesis(h) for h in untested]),
        ("Shelved, with why", [with_story(h) for h in shelved]),
        ("Rejected", [with_story(h) for h in closed]),
    ]
    return "\n\n".join(f"_{title}_\n\n" + ("\n".join(items) or "(none)") for title, items in groups)
