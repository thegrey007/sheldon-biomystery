"""Measured tests: verdicts that code writes from a measurement, where the model would otherwise judge its own
evidence. For tasks with no evaluator, such as BioMysteryBench.

    test_design   no tools   keys that the tested hypotheses disagree on, each with an exact definition
    test_predict  no tools   one call per hypothesis, which sees only that hypothesis and the keys: the values
                             it implies. It cannot see the data, so it cannot fit a prediction to a value
    separation    code       a key separates when two hypotheses predict values that cannot both hold; with no
                             such key the design is asked once more, then the round falls back
    test_measure  shell      an agent that sees neither the hypotheses nor the predictions computes the keys;
                             its script writes them to a JSON file, which the harness reads
    control       optional   the same agent plants a known value in a copy of the data and records what the
                             script recovered; a test whose control is not recovered decides nothing
    verdicts      code       on each key where the value did not treat every hypothesis alike: a failed
                             prediction refutes; a held one supports only where it excluded a competing
                             prediction, so a hypothesis that predicts wide ranges gains nothing

    defenders     optional   the first hypotheses of the measured order join each later test, also when
                             shelved, so that the hypotheses that the decision ranks faced the same last test

Parameters: `measured_tests` (off, replace, add), `measured_control` (bool), `measured_max_hypotheses` (5),
`measured_defenders` (0: off), `test_measure_probe_calls` (20).
"""

from __future__ import annotations

import asyncio
import json
import math
import re
import shutil
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from sheldon.core.types import Usage
from sheldon.methods.sheldon.run import Run, Step, staged
from sheldon.methods.sheldon.state import TESTED, Hypothesis
from sheldon.methods.stage import submit_tool

OPS = ("<", "<=", ">", ">=", "between", "==", "!=", "in")
#: A control counts as recovered when a number comes back within this fraction of what was planted.
CONTROL_TOLERANCE = 0.25


class KeyDraft(BaseModel):
    name: str = Field(default="", description="snake_case name of one quantity")
    definition: str = Field(
        default="",
        description="Exactly how to compute it from the data files: which files, samples, genes or regions, "
        "which statistic, which units. Another analyst must get the same value from this text alone",
    )
    kind: Literal["number", "label"] = Field(default="number", description="number, or label (a name or an id)")


class DesignOut(BaseModel):
    keys: list[KeyDraft] = Field(default_factory=list, description="1 to 6 quantities")
    separates: str = Field(default="", description="Why the hypotheses must disagree on these quantities")


class PredictionDraft(BaseModel):
    key: str = Field(default="", description="The key name, exactly as given")
    op: Literal["<", "<=", ">", ">=", "between", "==", "!=", "in"] = "=="
    value: str = Field(default="", description="A number or a label; for `between` the low end; for `in` a "
                       "comma-separated list")
    high: str = Field(default="", description="`between` only: the high end")


class PredictOut(BaseModel):
    predictions: list[PredictionDraft] = Field(default_factory=list)
    reasoning: str = Field(default="", description="Why the hypothesis implies these values")


class MeasureOut(BaseModel):
    script_path: str = Field(default="", description="Path of the script that computed the values")
    notes: str = Field(default="", description="How each key was computed, and any key you could not compute")


SUBMIT_DESIGN = submit_tool("submit_test_design", "Submit the quantities to measure. Call once.", DesignOut)
SUBMIT_PREDICTIONS = submit_tool("submit_predictions", "Submit what the hypothesis predicts. Call once.", PredictOut)
SUBMIT_MEASUREMENT = submit_tool("submit_measurement", "Submit after the script has written the values file. "
                                 "Call once, at the end.", MeasureOut)


# -- values and predictions ------------------------------------------------------


def number(value: Any) -> float | None:
    """A finite number from a JSON value or a string such as `-1.8` or `12%`; None for anything else."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(value) else None
    text = str(value or "").strip().rstrip("%").replace(",", "")
    try:
        x = float(text)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def label(value: Any) -> str:
    """A label compared without case, outer spaces, quotes or end punctuation."""
    return re.sub(r"\s+", " ", str(value).strip().strip("\"'`").strip(" .;:")).lower()


def items(value: Any) -> set[str]:
    """A list value, or a comma-separated string, as a set of labels."""
    parts = value if isinstance(value, (list, tuple, set)) else str(value or "").split(",")
    return {label(p) for p in parts if label(p)}


def _same(a: Any, b: Any) -> bool:
    x, y = number(a), number(b)
    if x is not None and y is not None:
        return math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12)
    if isinstance(a, (list, tuple, set)) or "," in str(b):
        return items(a) == items(b)
    return label(a) == label(b)


def holds(pred: dict[str, Any], value: Any) -> bool | None:
    """Whether a measured value satisfies a prediction; None when the two cannot be compared."""
    op = pred.get("op")
    if value is None or op not in OPS:
        return None
    if op in ("==", "!="):
        same = _same(value, pred.get("value"))
        return same if op == "==" else not same
    if op == "in":
        allowed = items(pred.get("value"))
        if isinstance(value, (list, tuple, set)):
            return items(value) <= allowed
        x = number(value)
        if x is not None and all(number(a) is not None for a in allowed):
            return any(math.isclose(x, number(a), rel_tol=1e-9) for a in allowed)
        return label(value) in allowed
    x, bound = number(value), number(pred.get("value"))
    if x is None or bound is None:
        return None
    if op == "between":
        high = number(pred.get("high"))
        if high is None:
            return None
        low, high = sorted((bound, high))
        return low <= x <= high
    return {"<": x < bound, "<=": x <= bound, ">": x > bound, ">=": x >= bound}[op]


def _interval(pred: dict[str, Any]) -> tuple[float, float, bool, bool] | None:
    """The numbers a numeric prediction allows, as (low, high, low open, high open)."""
    op, x = pred.get("op"), number(pred.get("value"))
    if x is None:
        return None
    if op == "<":
        return (-math.inf, x, True, True)
    if op == "<=":
        return (-math.inf, x, True, False)
    if op == ">":
        return (x, math.inf, True, True)
    if op == ">=":
        return (x, math.inf, False, True)
    if op == "==":
        return (x, x, False, False)
    if op == "between":
        high = number(pred.get("high"))
        if high is None:
            return None
        low, high = sorted((x, high))
        return (low, high, False, False)
    return None


def _apart(a: tuple[float, float, bool, bool], b: tuple[float, float, bool, bool]) -> bool:
    """Whether two intervals have no number in common."""
    if a[1] < b[0] or b[1] < a[0]:
        return True
    if a[1] == b[0]:
        return a[3] or b[2]
    if b[1] == a[0]:
        return b[3] or a[2]
    return False


def _labels(pred: dict[str, Any]) -> tuple[set[str], bool] | None:
    """The labels a prediction allows, as (set, is the complement)."""
    op = pred.get("op")
    if op == "==":
        return items(pred.get("value")), False
    if op == "in":
        return items(pred.get("value")), False
    if op == "!=":
        return items(pred.get("value")), True
    return None


def conflict(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Whether no value can satisfy both predictions. Unsure cases count as no conflict."""
    ia, ib = _interval(a), _interval(b)
    if ia is not None and ib is not None:
        return _apart(ia, ib)
    la, lb = _labels(a), _labels(b)
    if la is None or lb is None:
        return False
    (sa, ca), (sb, cb) = la, lb
    if not sa or not sb:
        return False
    if ca and cb:
        return False
    if ca:
        return sb <= sa
    if cb:
        return sa <= sb
    if a.get("op") == "==" and b.get("op") == "==" and ("," in str(a.get("value")) or "," in str(b.get("value"))):
        return sa != sb
    return not (sa & sb)


def separating(keys: list[str], predictions: dict[str, list[dict[str, Any]]]) -> list[str]:
    """The keys on which two hypotheses make predictions that cannot both hold."""
    out = []
    for key in keys:
        by_h = [(hid, p) for hid, preds in predictions.items() for p in preds if p.get("key") == key]
        if any(conflict(p, q) for i, (h1, p) in enumerate(by_h) for h2, q in by_h[i + 1:] if h1 != h2):
            out.append(key)
    return out


ABSTAINED = "abstained"


def deciding(predictions: dict[str, list[dict[str, Any]]], outcome: dict[str, dict[str, bool | None]]) -> list[str]:
    """The keys on which the measured value did not treat every hypothesis alike: a prediction held for one
    hypothesis and not for another, or one hypothesis predicted where another predicted nothing. A key on which
    every prediction held, or every one failed, tells the hypotheses apart in no way. Hypotheses that made no
    prediction at all take no part."""
    takers = [hid for hid, preds in predictions.items() if preds]
    names = list(dict.fromkeys(p["key"] for hid in takers for p in predictions[hid]))
    out = []
    for name in names:
        states = set()
        for hid in takers:
            if not any(p["key"] == name for p in predictions[hid]):
                states.add(ABSTAINED)
            elif outcome.get(hid, {}).get(name) is not None:
                states.add(bool(outcome[hid][name]))
        if len(states) > 1 and states & {True, False}:
            out.append(name)
    return out


def scored(predictions: dict[str, list[dict[str, Any]]], outcome: dict[str, dict[str, bool | None]]
           ) -> dict[str, dict[str, bool]]:
    """The predictions that count, as hypothesis -> key -> held. On a deciding key a failed prediction counts;
    a held one counts only when it conflicts with the prediction of another hypothesis on that key, so that
    it could have failed where a competitor held."""
    keys = set(deciding(predictions, outcome))
    out: dict[str, dict[str, bool]] = {}
    for hid, preds in predictions.items():
        for pred in preds:
            name, ok = pred["key"], outcome.get(hid, {}).get(pred["key"])
            if name not in keys or ok is None:
                continue
            risky = any(conflict(pred, q) for other, qs in predictions.items() if other != hid
                        for q in qs if q["key"] == name)
            if ok is False or risky:
                out.setdefault(hid, {})[name] = bool(ok)
    return out


def control_recovered(control: Any) -> bool:
    """Whether a control file records a recovered value: equal labels, or numbers within the tolerance."""
    if not isinstance(control, dict) or "planted" not in control or "recovered" not in control:
        return False
    planted, recovered = control["planted"], control["recovered"]
    x, y = number(planted), number(recovered)
    if x is not None and y is not None:
        return abs(y - x) <= CONTROL_TOLERANCE * max(abs(x), 1e-12)
    return _same(recovered, planted)


# -- the test --------------------------------------------------------------------


def _hypotheses(run: Run) -> list[Hypothesis]:
    """At most `measured_max_hypotheses`: first the `measured_defenders` first hypotheses of the measured order,
    whatever their status, then the live tested hypotheses, those tested this round first."""
    s = run.state
    size = max(2, int(run.param("measured_max_hypotheses", 5)))
    defenders = s.measured_order()[: min(int(run.param("measured_defenders", 0)), size - 1)]
    taken = {h.id for h in defenders}
    live = [h for h in s.of(TESTED) if h.id not in taken]
    this_round = set(s.tested_by_round.get(run.round, []))
    live.sort(key=lambda h: (h.id not in this_round, -s.measured_score(h.id)))
    return (defenders + live)[:size]


def _render_keys(keys: list[dict[str, Any]]) -> str:
    return "\n".join(f"- `{k['name']}` ({k['kind']}): {k['definition']}" for k in keys)


def _observation_contents(run: Run) -> str:
    """What has been found so far, without the verdicts: the measuring agent must not learn the hypotheses."""
    obs = run.state.observations.values()
    return "\n".join(f"- {o.content}" for o in obs if o.origin != "measured_test") or "(none yet)"


def _clean_keys(out: DesignOut | None) -> list[dict[str, Any]]:
    keys, seen = [], set()
    for k in (out.keys if out else [])[:6]:
        name = re.sub(r"[^a-z0-9_]+", "_", k.name.strip().lower()).strip("_")
        if name and name not in seen and k.definition.strip():
            seen.add(name)
            keys.append({"name": name, "definition": k.definition.strip(), "kind": k.kind})
    return keys


async def _design(run: Run, hs: list[Hypothesis], feedback: str) -> tuple[list[dict[str, Any]], str, Usage]:
    s = run.state
    step = Step("test_design", dict(
        run.base_context(), hypotheses="\n".join(s.render_hypothesis(h) for h in hs),
        observations=s.render_observations(), feedback=feedback, measured=s.render_measured(),
    ), DesignOut, SUBMIT_DESIGN, "test_design", steps=2, allow_search=False)
    asked = await staged(run, step)
    keys = _clean_keys(asked.parsed)
    return keys, (asked.parsed.separates if asked.parsed else ""), asked.usage


async def _predict(run: Run, h: Hypothesis, keys: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], Usage]:
    step = Step("test_predict", dict(
        run.base_context(), hypothesis=h.statement, keys=_render_keys(keys),
    ), PredictOut, SUBMIT_PREDICTIONS, f"test_predict.{h.id}", steps=2, allow_search=False)
    asked = await staged(run, step)
    names = {k["name"] for k in keys}
    preds = []
    for p in (asked.parsed.predictions if asked.parsed else []):
        key = re.sub(r"[^a-z0-9_]+", "_", p.key.strip().lower()).strip("_")
        if key in names and p.op in OPS and str(p.value).strip():
            preds.append({"key": key, "op": p.op, "value": str(p.value).strip(), "high": str(p.high).strip()})
    return preds, asked.usage


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _remove_control(ws: Path, control_file: str, control_dir: str) -> None:
    """Deletes the planted copies and their description, so that later stages cannot take the planted effect
    for a property of the data. The trace and the state keep the control record."""
    if control_dir:
        shutil.rmtree(ws / control_dir, ignore_errors=True)
    if control_file:
        (ws / control_file).unlink(missing_ok=True)


async def _measure(run: Run, keys: list[dict[str, Any]], folder: str, control: bool
                   ) -> tuple[dict[str, Any], Any, str, Usage, list[str]]:
    values_file = f"{folder}/values.json"
    control_file = f"{folder}/control.json" if control else ""
    control_dir = f"{folder}/control_copies" if control else ""
    step = Step("test_measure", dict(
        run.base_context(), keys=_render_keys(keys), observations=_observation_contents(run), folder=folder,
        values_file=values_file, control_file=control_file, control_dir=control_dir,
    ), MeasureOut, SUBMIT_MEASUREMENT, "test_measure", steps=int(run.param("test_measure_probe_calls", 20)))
    ws = Path(run.workspace()) if run.workspace() else None
    if ws:
        (ws / folder).mkdir(parents=True, exist_ok=True)
    try:
        asked = await staged(run, step)
    finally:
        found = _read_json(ws / values_file) if ws else None
        planted = _read_json(ws / control_file) if (ws and control_file) else None
        if ws:
            _remove_control(ws, control_file, control_dir)
    values = {}
    if isinstance(found, dict):
        names = {k["name"] for k in keys}
        values = {k: v for k, v in found.items() if k in names and v is not None}
    notes = asked.parsed.notes if asked.parsed else ""
    return values, planted, notes, asked.usage, [r.id for r in asked.retrievals]


def _file(run: Run, test: dict[str, Any], sources: list[str]) -> list[str]:
    """One observation per measured key, with a verdict per hypothesis that predicted it, written by code."""
    filed = []
    for key in test["keys"]:
        name = key["name"]
        if name not in test["values"]:
            continue
        verdicts = []
        for hid, preds in test["predictions"].items():
            ok = test["outcome"].get(hid, {}).get(name)
            pred = next((p for p in preds if p["key"] == name), None)
            if pred is None:
                continue
            counts = test["counted"] and name in test["scored"].get(hid, {})
            relation = ("supports" if ok else "refutes") if counts else "neutral"
            why = f"predicted {pred['op']} {pred['value']}" + (f" and {pred['high']}" if pred["op"] == "between" else "")
            why += ": held" if ok else ": did not hold" if ok is False else ": not comparable"
            if not counts:
                if not test["counted"]:
                    reason = test.get("why_not_counted") or "the test does not count"
                elif ok is None:
                    reason = "not comparable"
                elif name not in test["deciding"]:
                    reason = "the value treated every hypothesis alike"
                else:
                    reason = "every competing prediction on this key allowed the same value"
                why += f" (not counted: {reason})"
            verdicts.append({"hypothesis": hid, "relation": relation, "why": why})
        content = f"Measured test of round {test['round']}: {name} = {test['values'][name]} ({key['definition'][:300]})"
        o = run.state.observe(content, "", sources, run.round, "measured_test", verdicts)
        if o is not None:
            filed.append(o.id)
    return filed


async def run_test(run: Run) -> tuple[Usage, bool]:
    """One measured test over the hypotheses of `_hypotheses`. Returns (usage, whether verdicts were filed)."""
    ctx, s = run.ctx, run.state
    usage = Usage()
    hs = _hypotheses(run)
    if len(hs) < 2:
        ctx.trace.log("measured.skipped", round=run.round, reason="fewer than 2 hypotheses to test")
        return usage, False
    feedback, keys, predictions, apart = "", [], {}, []
    for attempt in (1, 2):
        keys, why, u = await _design(run, hs, feedback)
        usage += u
        if not keys:
            feedback = "The last design had no usable key: give each key a name and a definition."
            continue
        results = await asyncio.gather(*(_predict(run, h, keys) for h in hs))
        predictions = {h.id: preds for h, (preds, _u) in zip(hs, results)}
        for _preds, u in results:
            usage += u
        apart = separating([k["name"] for k in keys], predictions)
        ctx.trace.log("measured.design", round=run.round, attempt=attempt, keys=keys, separates=why[:600],
                      predictions=predictions, separating=apart)
        if apart:
            break
        table = "\n".join(f"- {hid}: " + "; ".join(f"{p['key']} {p['op']} {p['value']}" for p in preds)
                          for hid, preds in predictions.items())
        feedback = ("On the last keys every hypothesis predicted values that can all hold at once, so the "
                    "measurement could not tell them apart. Their predictions were:\n" + table +
                    "\nChoose quantities on which these hypotheses must give values that exclude each other.")
    if not apart:
        ctx.trace.log("measured.skipped", round=run.round, reason="no key separates the hypotheses")
        return usage, False
    use_control = bool(run.param("measured_control", False))
    values, control, notes, u, sources = await _measure(run, keys, f"measured_r{run.round}", use_control)
    usage += u
    recovered = control_recovered(control) if use_control else None
    counted, why_not = True, ""
    if not values:
        counted, why_not = False, "the values file was missing or empty"
    elif use_control and not recovered:
        counted, why_not = False, "the positive control was not recovered"
    outcome = {hid: {p["key"]: holds(p, values.get(p["key"])) for p in preds} for hid, preds in predictions.items()}
    test = {"round": run.round, "keys": keys, "predictions": predictions, "separating": apart,
            "deciding": deciding(predictions, outcome), "scored": scored(predictions, outcome), "values": values,
            "outcome": outcome, "control": control, "control_recovered": recovered, "counted": counted,
            "why_not_counted": why_not, "notes": notes[:600]}
    s.measured.append(test)
    filed = _file(run, test, sources)
    ctx.trace.log("measured.done", round=run.round, values=values, outcome=outcome, deciding=test["deciding"],
                  scored=test["scored"], counted=counted,
                  why_not_counted=why_not, control=control, control_recovered=recovered, observations=filed,
                  scores={hid: s.measured_score(hid) for hid in predictions})
    return usage, counted and bool(filed)
