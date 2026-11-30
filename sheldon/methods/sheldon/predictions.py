"""`predictions: true`: every hypothesis states what else must be true if it is right.

A hypothesis found by one signal can only be re-confirmed by that signal. Its
rivals were found the same way, so testing the signal again cannot tell them
apart. A prediction is a downstream consequence in an if/then form with a
rival: "if this hypothesis is right, then X; if rival R is right instead, then
Y", so that one check favours one of the two. Each one is checked with a
command and comes out confirmed, contradicted or unclear.

No prompt text here gives a worked example from any domain: examples leak
into the answers of the tasks under test.

What the switch changes, and nothing else:

    explore             each hypothesis lists 1-3 predictions (p1, p2, ...)
    candidate analysis  checks the predictions of the hypotheses under test
    comparative ...     (`prediction_checks`) and may check the leaders' ones
    exploit             a refinement lists its own predictions; one with a
                        contradicted prediction is repaired, refined or shelved
    every stage         sees each hypothesis's predictions with their status,
                        and the run's list of them, with a line on what to do

The schemas are the stage's own with fields added (`augment`), all optional, so
a reply that leaves them out still parses. Off, nothing here runs. Composes with
`assumptions: true`: both add their own fields and their own prompt block.
"""

from __future__ import annotations

import re
from dataclasses import replace
from typing import Any, Literal, get_args, get_origin

from pydantic import BaseModel, Field, create_model

from sheldon.core.probes import Retrieval
from sheldon.methods.stage import Prompt, submit_tool

#: Most predictions one hypothesis carries.
MAX_PER_HYPOTHESIS = 4

PREDICTIONS_FIELD = (
    "1-3 predictions, each one sentence in this form: 'If this hypothesis is right, then <a "
    "consequence elsewhere in the data that a command can check>; if <a rival: another hypothesis's "
    "id, or the most likely alternative> is right instead, then <what that rival predicts for the "
    "same check>.' The consequence is not the signal this hypothesis was found by, and not a "
    "restatement of it. The two halves must differ, so the check's result favours one side. At "
    "least one prediction is one whose failure would rule this hypothesis out. For a refinement, "
    "list its own predictions; an existing prediction can be reused by its id (p1, p2, ...)."
)


class PredictionCheck(BaseModel):
    prediction: str = Field(default="", description="The prediction's id (p1, p2, ...)")
    status: Literal["confirmed", "contradicted", "unclear"] = Field(
        default="unclear", description="confirmed: the data shows it; contradicted: the data shows the "
        "opposite; unclear: a command was run and its result does not settle it")
    why: str = Field(default="", description="What the command found, with the numbers, and which half "
                     "of the prediction it matched: this hypothesis's, the rival's, or neither")
    sources: list[str] = Field(default_factory=list, description="Retrieval ids it rests on")


CHECKS_FIELD = (
    "Every prediction you checked in this call, each with a command run for it: its id, whether it was "
    "confirmed, contradicted or is unclear, what the command found and which half it matched, and the "
    "retrieval ids. Check every unchecked prediction of the hypotheses you are testing."
)


def enabled(run: Any) -> bool:
    return bool(run.param("predictions", False))


def configure(run: Any) -> None:
    run.state.predict_on = enabled(run)
    if run.state.predict_on:
        run.ctx.trace.log("predictions.on")


# -- schemas -------------------------------------------------------------------

_AUGMENTED: dict[type[BaseModel], type[BaseModel]] = {}


def _list_item(annotation: Any) -> type[BaseModel] | None:
    if get_origin(annotation) is list:
        args = get_args(annotation)
        if args and isinstance(args[0], type) and issubclass(args[0], BaseModel):
            return args[0]
    return None


def augment(model: type[BaseModel]) -> type[BaseModel]:
    """`model` with the prediction fields added wherever they belong: a claim
    (`statement` and `rationale`) gets `predictions`, an answer that files
    observations with verdicts gets `prediction_checks`, and every list of
    models inside is augmented the same way."""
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
    if "statement" in fields and "rationale" in fields and "predictions" not in fields:
        extra["predictions"] = (list[str], Field(default_factory=list, description=PREDICTIONS_FIELD))
    if files_observations and "prediction_checks" not in fields:
        extra["prediction_checks"] = (list[PredictionCheck], Field(default_factory=list, description=CHECKS_FIELD))
    out = create_model(f"{model.__name__}WithPredictions", __base__=model, **extra) if extra else model
    if out.__doc__ is None and model.__doc__:
        out.__doc__ = model.__doc__
    _AUGMENTED[model] = out
    return out


# -- what each stage is told -----------------------------------------------------

_HEAD = (
    "## Predictions\n\n"
    "Each hypothesis lists its predictions (p1, p2, ...), each in the form: if this hypothesis is "
    "right, then X; if a named rival is right instead, then Y. The signal a hypothesis was found by "
    "is shared by rivals found the same way, so it cannot tell them apart. A prediction whose two "
    "halves differ can: its check favours one side."
)

_STAGE = {
    "explore": (
        "For every hypothesis you propose, write 1-3 predictions in `predictions`, each in the form "
        "'If this hypothesis is right, then ...; if <rival> is right instead, then ...'. Name a real "
        "rival: another hypothesis on the list by its id, or the most likely alternative. The "
        "consequence must be checkable with a command and must not restate the signal the hypothesis "
        "came from. If both halves would come out the same, the prediction is no use: pick another "
        "consequence. Make at least one a prediction whose failure would rule the hypothesis out."
    ),
    "select": "Prefer hypotheses whose predictions are still unchecked.",
    "candidate_analysis": (
        "Check every unchecked prediction of the hypotheses under test with a command, and report each "
        "in `prediction_checks`: confirmed if the result matches this hypothesis's half, contradicted "
        "if it matches the rival's half or the opposite of this one's, unclear if it settles neither. "
        "In `why`, give the numbers and say which half they matched. A confirmed prediction counts for "
        "its hypothesis and against the named rival; a contradicted one counts against its hypothesis."
    ),
    "comparative_analysis": (
        "Use the predictions to separate the leading hypotheses. Check first the unchecked ones whose "
        "two halves split the leaders, report them in `prediction_checks` (confirmed, contradicted or "
        "unclear, with the numbers and which half they matched), and weigh each hypothesis by how its "
        "predictions came out, not only by the signal it was found by."
    ),
    "exploit": (
        "A hypothesis with a contradicted prediction is repaired, refined or shelved, citing the "
        "prediction. A rival favoured by that check is kept or strengthened. When you refine, write "
        "the new claim's predictions in the same if/then form with a rival."
    ),
    "finalize": (
        "Prefer the answer whose predictions were checked and came out on its side over one supported "
        "only by the signal it was found by. If a candidate's predictions came out on a rival's side, "
        "say so and weigh it down."
    ),
}


def block(run: Any, tag: str) -> str:
    stage = tag.split(".")[0]
    if stage not in _STAGE:
        return ""
    return f"{_HEAD}\n\n{_STAGE[stage]}\n\n**Predictions so far**\n\n{run.state.render_predictions()}"


def adapt(run: Any, step: Any) -> Any:
    if not getattr(run.state, "predict_on", False):
        return step
    schema = augment(step.schema)
    if schema is step.schema:
        return step
    tool = submit_tool(step.tool["name"], step.tool.get("description", ""), schema)
    return replace(step, schema=schema, tool=tool)


def extend(run: Any, tag: str, prompt: Prompt) -> Prompt:
    if not getattr(run.state, "predict_on", False):
        return prompt
    extra = block(run, tag)
    return Prompt(system=prompt.system, user=f"{prompt.user}\n\n{extra}") if extra else prompt


# -- filing ----------------------------------------------------------------------

_ID = re.compile(r"^\[?(p\d+)\]?\s*[:.\-)]?\s*", re.I)


def link(run: Any, h: Any, items: list[str] | None) -> list[str]:
    """Attach `items` to `h`: an existing id is reused, new text is filed under
    `h`. Returns the ids added."""
    s = run.state
    if not getattr(s, "predict_on", False) or h is None:
        return []
    added = []
    for raw in items or []:
        text = str(raw or "").strip()
        if not text:
            continue
        m = _ID.match(text)
        ref = m.group(1).lower() if m else ""
        p = s.predictions.get(ref) if ref else None
        if p is None:
            p = s.predict(_ID.sub("", text, count=1).strip() if ref else text, h.id, run.round)
        if p is None:
            continue
        if p.id not in h.predictions and len(h.predictions) < MAX_PER_HYPOTHESIS:
            h.predictions.append(p.id)
            added.append(p.id)
    if added:
        run.ctx.trace.log("prediction.link", round=run.round, hypothesis=h.id, added=added,
                          texts={pid: s.predictions[pid].text for pid in added})
    return added


def file_checks(run: Any, checks: list[Any] | None, retrievals: list[Retrieval], origin: str) -> list[str]:
    s = run.state
    if not getattr(s, "predict_on", False):
        return []
    own = [r.id for r in retrievals]
    done = []
    for c in checks or []:
        m = _ID.match(str(getattr(c, "prediction", "") or "").strip())
        pid = m.group(1).lower() if m else ""
        if pid not in s.predictions:
            continue
        sources = [x for x in (getattr(c, "sources", None) or []) if str(x).strip()] or own
        s.check_prediction(pid, c.status, c.why, sources, run.round, origin)
        done.append(f"{pid}:{c.status}")
    if done:
        run.ctx.trace.log("prediction.check", round=run.round, origin=origin, checks=done)
    return done
