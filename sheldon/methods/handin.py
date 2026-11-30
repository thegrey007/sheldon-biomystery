"""Checking a stage's hand-in before its conversation ends.

A stage hands its work back by calling its `submit_*` tool, and only what is on
that form is kept. On the BioMysteryBench arm runs about half of all testing
work was done and then discarded at this one point
(`analysis/trace_viewer/handin.py`): the form came in wrapped in an extra key
or with a list pasted as text and read as empty, or the model stopped talking
without submitting, or the budget ran out mid-test with nothing saved. Each
time the conversation had already ended, and the only fallback was a fresh
call that saw the model's closing notes and none of its shell output.

`handin_checks: true` (the default) changes that, on engines that run the tool
loop themselves (`toolloop`, and session mode):

  * the form is read when it is handed in, repaired where its shape is only
    wrong (`read`), and checked against what the stage needs (`require`); a
    form that still fails goes back to the model as a tool error, in the same
    conversation, at most `handin_retries` times;
  * a model that stops without submitting is asked once, in the same
    conversation, to submit (`NUDGE`);
  * a test the budget or the step cap cuts off gets one closing turn, past the
    cap, in which it can only submit (`CLOSE`);
  * the fallback call that rebuilds a missing form also gets the stage's
    command outputs (`digest`), not only its notes.

`handin_checks: false` restores the old behaviour exactly.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any, get_args, get_origin

import yaml
from pydantic import BaseModel, ValidationError

from sheldon.core.llm import coerce

#: what the stage needs on its form, beyond being readable: a problem, or None
Require = Callable[[Any], str | None]

NUDGE = (
    "You ended this step without calling `{tool}`, so nothing you found is kept. "
    "Call `{tool}` now, with everything you found. Make no other tool call."
)
CLOSE = (
    "No more tool calls will run: the budget for this step is spent. Call `{tool}` now with "
    "everything you have found so far; nothing is kept otherwise."
)
REJECTED = "Not recorded: {problem} Call `{tool}` again with the whole form."


def on(param: Callable[[str, Any], Any]) -> bool:
    return bool(param("handin_checks", True))


def _list_fields(schema: type[BaseModel]) -> set[str]:
    out = set()
    for name, f in schema.model_fields.items():
        ann = f.annotation
        if get_origin(ann) is list or any(get_origin(a) is list for a in get_args(ann)):
            out.add(name)
    return out


def _fragment(key: str, text: str) -> dict[str, Any] | None:
    """`text` read as the rest of a JSON object that starts at `key`: the
    explore form sometimes arrives with every field written into the first
    one, '[...], "observation_regions": [...], "hypotheses": [...]'."""
    try:
        got = json.loads(f"{{{json.dumps(key)}: {text.strip()}}}")
    except ValueError:
        return None
    return got if isinstance(got, dict) and len(got) > 1 else None


def _yaml(text: str) -> Any:
    """`text` as YAML, if that gives a list or an object; a form's observations
    sometimes arrive written out as a YAML block."""
    try:
        got = yaml.safe_load(text)
    except yaml.YAMLError:
        return None
    return got if isinstance(got, (list, dict)) else None


def repair(schema: type[BaseModel], payload: Any) -> Any:
    """`payload` reshaped toward `schema` where only its shape is wrong."""
    from sheldon.methods.stage import _unstring  # noqa: PLC0415 - stage imports this module

    if not isinstance(payload, dict):
        return payload
    fields = set(schema.model_fields)
    # The whole form nested under one key that is not a field ({"parameter": {...}}).
    while len(payload) == 1:
        (k, v), = payload.items()
        if k in fields:
            break
        if isinstance(v, str):
            v = _unstring(v) if v.strip()[:1] in "[{" else _yaml(v)
        if not isinstance(v, dict):
            break
        payload = v
    payload = _unstring(payload)
    lists = _list_fields(schema)
    out = dict(payload)
    for k, v in payload.items():
        if not isinstance(v, str) or not v.strip():
            continue
        frag = _fragment(k, v) if k in fields else None
        if frag:
            for fk, fv in frag.items():
                if fk == k or not out.get(fk):
                    out[fk] = fv
            continue
        if k in lists:
            got = _yaml(v)
            if isinstance(got, dict):
                got = [got]
            if isinstance(got, list) and all(isinstance(x, dict) for x in got):
                out[k] = got
    return coerce(schema, out)


def read(schema: type[BaseModel], payload: Any) -> tuple[Any | None, str | None]:
    """The form, repaired if need be, or why it cannot be read."""
    if not isinstance(payload, dict):
        return None, "the call's arguments are not an object of named fields."
    fields = set(schema.model_fields)
    try:
        fixed = repair(schema, payload)
    except Exception:  # noqa: BLE001 - an unrepairable payload is reported, not raised
        fixed = payload
    if isinstance(fixed, dict) and fixed and not (set(fixed) & fields):
        return None, (f"none of the keys you sent ({', '.join(sorted(fixed))}) is a field of this form. "
                      f"Put the fields ({', '.join(sorted(fields))}) at the top level of the call.")
    try:
        return schema.model_validate(fixed), None
    except ValidationError as e:
        errs = "; ".join(f"{'.'.join(str(x) for x in err['loc']) or 'form'}: {err['msg']}"
                         for err in e.errors()[:3])
        return None, f"the form could not be read ({errs}). Send lists as JSON lists, not as text."


def checker(schema: type[BaseModel], require: Require | None = None) -> Callable[[str, dict], str | None]:
    """The check `converse` runs on a submit call: a problem to send back, or None."""
    def check(_name: str, payload: dict) -> str | None:
        parsed, problem = read(schema, payload)
        if problem:
            return problem
        return require(parsed) if require is not None else None
    return check


def loop_kwargs(tool: str, schema: type[BaseModel], require: Require | None, retries: int = 2) -> dict[str, Any]:
    return {"check": checker(schema, require), "check_retries": retries,
            "nudge": NUDGE.format(tool=tool), "close": CLOSE.format(tool=tool)}


def digest(tool_calls: list[Any], skip: set[str], limit: int = 12000, each: int = 1500) -> str:
    """The stage's commands and what they printed, newest kept first when the
    whole does not fit: what a rebuilt form needs and the closing notes lack."""
    parts: list[str] = []
    used = 0
    for c in reversed(tool_calls or []):
        if c.name in skip or c.result is None:
            continue
        args = json.dumps(c.input, ensure_ascii=False)[:300]
        block = f"$ {c.name} {args}\n{str(c.result)[:each]}"
        if used + len(block) > limit:
            break
        parts.append(block)
        used += len(block)
    return "\n\n".join(reversed(parts))


# ---- what each stage needs on its form ----

def judged(ids: list[str]) -> Require:
    """Every hypothesis in a batch needs an observation with a verdict naming it."""
    def need(out: Any) -> str | None:
        named = {v.hypothesis.strip() for o in (getattr(out, "observations", None) or []) for v in o.verdicts}
        missing = [h for h in ids if h not in named]
        if not missing:
            return None
        return (f"no observation has a verdict naming {', '.join(missing)}, so "
                f"{'that hypothesis is' if len(missing) == 1 else 'those hypotheses are'} left untested. "
                "Every hypothesis you were given needs at least one observation whose verdicts name it "
                "by its exact id; a neutral verdict is allowed.")
    return need


def observed(out: Any) -> str | None:
    """A single test needs at least one observation."""
    if getattr(out, "observations", None):
        return None
    return "the form has no observations, so nothing you found is kept. List what you found under `observations`."


def proposed(out: Any) -> str | None:
    """Round 1 of explore needs hypotheses: without them nothing is tested."""
    if getattr(out, "hypotheses", None):
        return None
    return ("the form has no hypotheses, so the round has nothing to test. Fill in `hypotheses`, "
            "each with its statement and rationale.")
