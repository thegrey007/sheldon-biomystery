"""`prove_disprove: true`: every hypothesis carries a proving and a disproving
test; `atomic: true` (which turns it on) makes the hypothesis itself an atomic
claim settled by one test.

A hypothesis supported by a result that its rivals would produce too has been
confirmed by nothing. Here every claim names, when it is proposed, the test
whose result would show it right (the prover) and the test whose result would
show it wrong (the disprover). Candidate analysis must run both for every
hypothesis it tests; each result is filed as an observation with the verdict
it implies, so the denoise check tiers it and the judge rates it like any other
finding. Revise, select and finalize read the results.

Under `atomic: true` a hypothesis is one atomic claim -- a short,
self-contained sentence that conveys one piece of information about one
subject -- with one test and the results that make it true and false. A claim
that names several things is sent back (`atomic.several`).

No prompt text here gives a worked example from any domain: examples leak
into the answers of the tasks under test.

What the switch changes, and nothing else:

    explore             each hypothesis carries prover + disprover (or subject,
                        test, true_if, false_if); a form without them is sent back
    candidate analysis  runs every unrun test of the hypotheses under test and
                        reports it in `test_results`; a missing one is sent back;
                        a revision carries its own tests (else its parent's)
    exploit             a refinement and every standing split part carry their own
    every stage         sees each hypothesis's tests with their status, the run's
                        list of tests, and a line on what to do

The schemas are the stage's own with optional fields added, so a reply that
leaves them out still parses. Off, nothing here runs.
"""

from __future__ import annotations

import re
from dataclasses import replace
from typing import Any, Literal, get_args, get_origin

from pydantic import BaseModel, Field, create_model

from sheldon.core.probes import Retrieval
from sheldon.methods.sheldon import atomic as atom
from sheldon.methods.sheldon.state import SHELVED
from sheldon.methods.stage import Prompt, submit_tool

# -- the fields ---------------------------------------------------------------------

PROVER = (
    "One test that would show this hypothesis is right: the command or measurement to run on the data, "
    "and the result that would count as proof. A result that a rival hypothesis would produce as well "
    "proves nothing."
)
DISPROVER = (
    "One test that would show this hypothesis is wrong: the command or measurement to run on the data, "
    "and the result that would rule it out. It may be a different test from the prover."
)
SUBJECT = (
    "The one thing this hypothesis is about: a single entity, sample, value or label. Never a list."
)
STATEMENT = (
    "One atomic claim: a short, self-contained sentence that conveys one piece of information about the "
    "subject. It names the subject, can be understood without any other hypothesis, and is settled by a "
    "single test."
)
TEST = "The one check that settles the claim: the command or measurement to run on the data."
TRUE_IF = "The result of that test that makes the claim true."
FALSE_IF = "The result of that test that makes the claim false. The two must not both be possible at once."

RESULTS = "Every test you ran in this call, one entry each."


class ProverResult(BaseModel):
    test: str = Field(default="", description="The test's id (t1, t2, ...)")
    outcome: Literal["seen", "not seen", "unclear"] = Field(
        default="unclear", description="seen (the data shows the test's result), not seen (a command was run "
        "and the result did not appear), or unclear (a command was run and it settles neither)")
    finding: str = Field(default="", description="What the command printed, with the numbers")
    sources: list[str] = Field(default_factory=list, description="The retrieval ids it rests on")


class AtomicResult(BaseModel):
    test: str = Field(default="", description="The test's id (t1, t2, ...)")
    outcome: Literal["true", "false", "unclear"] = Field(
        default="unclear", description="true (the result that makes the claim true appeared), false (the "
        "result that makes it false appeared), or unclear (a command was run and it settles neither)")
    finding: str = Field(default="", description="What the command printed, with the numbers")
    sources: list[str] = Field(default_factory=list, description="The retrieval ids it rests on")


def enabled(run: Any) -> bool:
    return bool(run.param("prove_disprove", False)) or is_atomic(run)


def is_atomic(run: Any) -> bool:
    return bool(run.param("atomic", False))


def configure(run: Any) -> None:
    s = run.state
    s.tests_on, s.atomic_on = enabled(run), is_atomic(run)
    if s.tests_on:
        run.ctx.trace.log("tests.on", atomic=s.atomic_on)


# -- schemas -------------------------------------------------------------------------

_AUGMENTED: dict[tuple[type[BaseModel], bool, bool], type[BaseModel]] = {}


def _list_item(annotation: Any) -> type[BaseModel] | None:
    if get_origin(annotation) is list:
        args = get_args(annotation)
        if args and isinstance(args[0], type) and issubclass(args[0], BaseModel):
            return args[0]
    return None


def augment(model: type[BaseModel], atomic: bool, results: bool) -> type[BaseModel]:
    """`model` with the test fields added: every claim (a model with a
    `statement`) gets the prover and disprover, or the atomic fields; with
    `results`, a form that files observations gets `test_results`. Lists of
    models inside are augmented the same way (claims only)."""
    key = (model, atomic, results)
    if key in _AUGMENTED:
        return _AUGMENTED[key]
    fields = model.model_fields
    extra: dict[str, Any] = {}
    for name, f in fields.items():
        item = _list_item(f.annotation)
        if item is None:
            continue
        new_item = augment(item, atomic, False)
        if new_item is not item:
            extra[name] = (list[new_item], Field(default_factory=list, description=f.description))
    if "statement" in fields and "prover" not in fields and "test" not in fields:
        if atomic:
            extra["subject"] = (str, Field(default="", description=SUBJECT))
            extra["statement"] = (str, Field(default="", description=STATEMENT))
            extra["test"] = (str, Field(default="", description=TEST))
            extra["true_if"] = (str, Field(default="", description=TRUE_IF))
            extra["false_if"] = (str, Field(default="", description=FALSE_IF))
        else:
            extra["prover"] = (str, Field(default="", description=PROVER))
            extra["disprover"] = (str, Field(default="", description=DISPROVER))
    if results and "observations" in fields and "test_results" not in fields:
        item = AtomicResult if atomic else ProverResult
        extra["test_results"] = (list[item], Field(default_factory=list, description=RESULTS))
    out = create_model(f"{model.__name__}WithTests", __base__=model, **extra) if extra else model
    if out.__doc__ is None and model.__doc__:
        out.__doc__ = model.__doc__
    _AUGMENTED[key] = out
    return out


# -- checking a draft ------------------------------------------------------------------

def _g(d: Any, name: str) -> str:
    return str(getattr(d, name, "") or "").strip()


def draft_problem(run: Any, d: Any, label: str, skip: str = "") -> str | None:
    """Why the claim `d` lacks what the switch needs, or None. `skip` is a
    hypothesis id a duplicate may match (the claim being revised)."""
    s = run.state
    if not s.atomic_on:
        prover, disprover = _g(d, "prover"), _g(d, "disprover")
        if not prover or not disprover:
            gone = "prover" if not prover else "disprover"
            return (f"{label} has no {gone}. Every hypothesis needs a prover and a disprover, each a test "
                    "that can be run on the data and the result to look for.")
        if atom.same(prover, disprover):
            return (f"{label}'s prover and disprover are the same text. The prover is the result that would "
                    "show the claim right; the disprover the result that would show it wrong.")
        return None
    subject, statement = _g(d, "subject"), _g(d, "statement")
    many = atom.several(subject, statement)
    if many:
        return (f'{label} names several things ("{many}"). An atomic claim conveys one piece of information '
                "about one subject. Write one hypothesis per thing, each with its own test.")
    if not subject:
        return f"{label} has no subject. Name the one thing the claim is about in `subject`."
    if not atom.names_subject(subject, statement):
        return f'{label}\'s subject ("{subject}") does not appear in its statement. The statement must name its subject.'
    for name in ("test", "true_if", "false_if"):
        if not _g(d, name):
            return (f"{label} has no {name}. An atomic claim needs one test and the results that make it "
                    "true and false.")
    if atom.same(_g(d, "true_if"), _g(d, "false_if")):
        return f"{label}'s true_if and false_if are the same text. They are the two opposite results of its test."
    for h in s.hypotheses.values():
        if h.id == skip or h.status == SHELVED or not atom.same(h.subject, subject):
            continue
        if any(atom.same(s.tests[t].text.split(" -- true if:")[0], _g(d, "test")) for t in h.tests if t in s.tests):
            return f"{h.id} already makes this claim about this subject with the same test; refine {h.id} instead."
    return None


def _explore_need(run: Any) -> Any:
    def need(out: Any) -> str | None:
        for i, d in enumerate(getattr(out, "hypotheses", None) or [], 1):
            if not _g(d, "statement"):
                continue
            problem = draft_problem(run, d, f"hypothesis {i}")
            if problem:
                return problem
        return None
    return need


def _exploit_need(run: Any) -> Any:
    def need(out: Any) -> str | None:
        for op in getattr(out, "ops", None) or []:
            hid = _g(op, "hypothesis")
            if getattr(op, "op", "") == "refine" and _g(op, "statement"):
                problem = draft_problem(run, op, f"the refinement of {hid}", skip=hid)
                if problem:
                    return problem
            if getattr(op, "op", "") == "split":
                for i, p in enumerate(getattr(op, "parts", None) or [], 1):
                    if _g(p, "statement") and not getattr(p, "refuted", False):
                        problem = draft_problem(run, p, f"part {i} of the split of {hid}", skip=hid)
                        if problem:
                            return problem
        return None
    return need


def _under_test(step: Any) -> list[str]:
    ctx = step.context or {}
    if ctx.get("hypothesis_id"):
        return [str(ctx["hypothesis_id"])]
    return [str(e.get("id", "")) for e in (ctx.get("hypotheses") or []) if isinstance(e, dict)]


def _norm_id(text: str) -> str:
    m = re.search(r"\bt\d+\b", str(text or "").lower())
    return m.group(0) if m else ""


def _results_need(run: Any, ids: list[str]) -> Any:
    s = run.state

    def need(out: Any) -> str | None:
        reported = {_norm_id(r.test) for r in getattr(out, "test_results", None) or []}
        for hid in ids:
            h = s.hypotheses.get(hid)
            for tid in (h.tests if h else []):
                t = s.tests.get(tid)
                if t is None or t.status != "not run" or tid in reported:
                    continue
                what = f"the {t.kind} of {hid}" if t.kind in ("prover", "disprover") else f"the test of {hid}"
                return (f"test {tid} ({what}) is not in test_results. Run every test of the hypotheses you "
                        "are testing and report each one.")
        # A batch reports one result per hypothesis; a single test is its own result.
        revisions = list(out.results or []) if "results" in type(out).model_fields else [out]
        for r in revisions:
            if s.atomic_on and _g(r, "statement") and getattr(r, "revision_basis", ""):
                problem = draft_problem(run, r, "the revised claim", skip=_g(r, "hypothesis") or (ids[0] if ids else ""))
                if problem:
                    return problem
        return None
    return need


def _both(first: Any, second: Any) -> Any:
    if first is None:
        return second

    def need(out: Any) -> str | None:
        return first(out) or second(out)
    return need


def adapt(run: Any, step: Any) -> Any:
    s = run.state
    if not getattr(s, "tests_on", False):
        return step
    stage = step.tag.split(".")[0]
    results = stage == "candidate_analysis"
    schema = augment(step.schema, s.atomic_on, results)
    require = step.require
    if stage == "explore":
        require = _both(require, _explore_need(run))
    elif stage == "exploit":
        require = _both(require, _exploit_need(run))
    elif results:
        require = _both(require, _results_need(run, _under_test(step)))
    if schema is step.schema and require is step.require:
        return step
    tool = submit_tool(step.tool["name"], step.tool.get("description", ""), schema) \
        if schema is not step.schema else step.tool
    return replace(step, schema=schema, tool=tool, require=require)


# -- what each stage is told -------------------------------------------------------------

_HEAD = (
    "## Proving and disproving tests\n\n"
    "Every hypothesis carries two tests: a prover, whose result would show it is right, and a "
    "disprover, whose result would show it is wrong. A test counts only once a command has been run "
    "for it, and each result is filed as an observation like any other."
)

_HEAD_ATOMIC = (
    "## Atomic hypotheses\n\n"
    "Every hypothesis is an atomic claim: a short, self-contained sentence that conveys one piece of "
    "information about one subject, settled by one test with a yes-or-no result. A claim that combines "
    "several pieces of information is several hypotheses. A test counts only once a command has been run "
    "for it, and each result is filed as an observation like any other."
)

_STAGE = {
    "explore": (
        "For every hypothesis you propose, write a `prover` and a `disprover`. Each names a command or "
        "measurement that can be run on the data and the result to look for. Choose results that would "
        "come out differently if a rival hypothesis were right; a result every rival would also produce "
        "settles nothing."
    ),
    "select": "Prefer hypotheses whose tests have not been run yet.",
    "candidate_analysis": (
        "Run the prover and the disprover of every hypothesis you are testing, each with a command, and "
        "report each in `test_results`. You may run other checks as well and file them as observations as "
        "usual. If you revise a claim, give the revised claim its own `prover` and `disprover`."
    ),
    "comparative_analysis": (
        "Use the test results to separate the leading hypotheses. A hypothesis whose disprover was seen "
        "weighs down; one whose prover was seen and disprover was not weighs up."
    ),
    "exploit": (
        "Read each hypothesis's test results. A refinement, and every part of a split that stands, needs "
        "its own `prover` and `disprover`."
    ),
    "finalize": (
        "Prefer the answer whose prover was seen and whose disprover was not. Say which tests came out "
        "which way."
    ),
}

_STAGE_ATOMIC = {
    "explore": (
        "Break any claim that combines several pieces of information into separate hypotheses, one per "
        "piece. If you think the answer is one of several candidates, write one hypothesis per candidate, "
        "each with its own test. Never name several things in one hypothesis. Choose a test whose result "
        "would come out differently if a rival hypothesis were right."
    ),
    "select": "Prefer hypotheses whose test has not been run yet.",
    "candidate_analysis": (
        "Run the test of every hypothesis you are testing with a command, and report it in `test_results` "
        "as true, false or unclear, with what the command printed. If you revise a claim, the revised claim "
        "must be atomic too, with its own subject and test."
    ),
    "comparative_analysis": (
        "Use the test results to separate the leading hypotheses. A claim whose test came out false weighs "
        "down."
    ),
    "exploit": (
        "A refinement, and every part of a split that stands, must be atomic: one subject, one statement, "
        "one test."
    ),
    "finalize": "Prefer the answer whose test came out true. Say which tests came out which way.",
}


def block(run: Any, tag: str) -> str:
    stage = tag.split(".")[0]
    atomic = run.state.atomic_on
    lines = (_STAGE_ATOMIC if atomic else _STAGE)
    if stage not in lines:
        return ""
    head = _HEAD_ATOMIC if atomic else _HEAD
    return f"{head}\n\n{lines[stage]}\n\n**Tests so far**\n\n{run.state.render_tests()}"


def extend(run: Any, tag: str, prompt: Prompt) -> Prompt:
    if not getattr(run.state, "tests_on", False):
        return prompt
    extra = block(run, tag)
    return Prompt(system=prompt.system, user=f"{prompt.user}\n\n{extra}") if extra else prompt


# -- filing ------------------------------------------------------------------------------

def link(run: Any, h: Any, d: Any, parent: Any = None) -> list[str]:
    """File the tests `d` carries on `h`. A claim that carries none, revised
    from `parent`, takes its parent's tests afresh (not run). Returns the ids."""
    s = run.state
    if not getattr(s, "tests_on", False) or h is None:
        return []
    made = []
    if s.atomic_on:
        h.subject = _g(d, "subject") or h.subject
        test = _g(d, "test")
        if test:
            text = f"{test} -- true if: {_g(d, 'true_if') or '?'}; false if: {_g(d, 'false_if') or '?'}"
            t = s.add_test(h.id, "atomic", text, run.round)
            made += [t.id] if t else []
        problem = draft_problem(run, d, h.id, skip=h.id) if d is not None else None
        if problem:
            run.ctx.trace.log("atomic.violation", round=run.round, hypothesis=h.id, problem=problem[:300])
    else:
        for kind in ("prover", "disprover"):
            t = s.add_test(h.id, kind, _g(d, kind), run.round)
            made += [t.id] if t else []
    if not made and parent is not None:
        h.subject = h.subject or parent.subject
        for tid in parent.tests:
            p = s.tests.get(tid)
            t = s.add_test(h.id, p.kind, p.text, run.round) if p else None
            made += [t.id] if t else []
    if made:
        run.ctx.trace.log("tests.link", round=run.round, hypothesis=h.id, tests=made,
                          texts={tid: s.tests[tid].text[:300] for tid in made})
    return made


def _relation(kind: str, outcome: str) -> str:
    if kind == "prover" and outcome == "seen":
        return "supports"
    if kind == "disprover" and outcome == "seen":
        return "refutes"
    if kind == "atomic" and outcome in ("true", "false"):
        return "supports" if outcome == "true" else "refutes"
    return "neutral"


def file_results(run: Any, out: Any, retrievals: list[Retrieval], origin: str) -> list[str]:
    """File each reported test result as an observation with the verdict it
    implies on its hypothesis, and record it on the test. Returns the
    observation ids."""
    s = run.state
    if not getattr(s, "tests_on", False):
        return []
    own = [r.id for r in retrievals]
    filed, done = [], []
    for r in getattr(out, "test_results", None) or []:
        tid = _norm_id(r.test)
        t = s.tests.get(tid)
        if t is None:
            continue
        outcome = str(r.outcome)
        label = {"prover": "prover", "disprover": "disprover"}.get(t.kind, "test")
        content = f"Test {t.id} ({label} of {t.hypothesis}): {t.text} -> {outcome}. {r.finding.strip()}"
        sources = [x for x in (r.sources or []) if str(x).strip()] or own
        verdict = {"hypothesis": t.hypothesis, "relation": _relation(t.kind, outcome),
                   "why": f"{label} {t.id} came out {outcome}"}
        found, _ = s.observe_all(content, "", sources, run.round, origin, [verdict], owner=t.hypothesis)
        ids = [o.id for o in found]
        s.check_test(tid, outcome, r.finding, sources, run.round, origin, ids)
        filed += ids
        done.append(f"{tid}:{outcome}")
    if done:
        run.ctx.trace.log("tests.results", round=run.round, origin=origin, results=done, observations=filed)
    return filed
