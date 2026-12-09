"""`denoise: true`: every observation is checked before it counts as evidence.

An observation is one reading of noisy data: what one command printed. On the
BioMysteryBench arm runs SHELDON treated every reading as a fact. A gene read
16 times, at zero in two samples, was taken as the knocked-out gene, although
2,092 other genes were zero in the same samples; numbers no command had printed
were filed as findings; a pattern that flips under another reasonable analysis
was settled by convention. And a hypothesis proposed in round 2 or 3 was
judged against none of the findings made before it.

The switch adds two steps after each round's candidate analysis (and once
more before finalize):

    denoise   a fresh call with tools, shown the round's observations and the
              data but not the hypotheses, the verdicts or the leading answer.
              It runs six checks (re-derive, base rate, independent
              confirmation, analysis choices, technical explanation, detection
              floor) and files each observation as robust, fragile, artifact
              or unconfirmed, with the strongest statement that survived and
              what it does not establish. The tier rates that statement, not
              the original report: a mismatch with the reported numbers is
              recorded in `matches_original`, and fragile must name the check
              that pulled against it (`weak_point`). A statement whose numbers
              appear in none of the check's own command output is recorded
              unconfirmed.
    judge     one call with no tools: every robust finding against every live
              hypothesis, including ones proposed after it, on the checked
              statement. Its verdicts replace the ones written on the raw
              reading (kept in `raw_verdicts`).

A hypothesis proposed from observations already made names them, and what in
each led to it (`built_from`, on every claim's schema). Those findings count
as explained by it, not as support: a story written to fit a finding gets no
credit for predicting it. They still count against it, and break ties in the
ranking. Every other robust finding, including the test of what it predicted,
counts as support, so even a hypothesis built from every finding can earn it.

Only robust observations count as evidence (`State.evidence`): in the
support/refute counts, the ranking and the evidence lists. Every other
observation is still shown, with its tier, so a stage can decide what to test
next. The other stages are told what the tiers mean (`extend`). Off, nothing
here runs and no prompt changes. Not with `observations: attached`, which
files a finding under one hypothesis at a time: a finding here is judged
against all of them.

No prompt text gives a worked example from any domain: examples leak into
the answers of the tasks under test.
"""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from sheldon.core.types import Usage
from sheldon.methods import handin
from sheldon.methods.stage import Prompt, submit_tool

TIERS = ("robust", "fragile", "artifact", "unconfirmed")


class DenoiseCheck(BaseModel):
    check: str = Field(default="", description="Which check: re-derive, base rate, independent confirmation, "
                       "analysis choices, technical explanation, or detection floor")
    result: str = Field(default="", description="What it found, with the numbers")


#: the checks that can make a statement fragile; re-derive and base rate cannot
#: (a mismatch with the report is `matches_original`; a chance rate is artifact)
WEAK_CHECKS = ("independent confirmation", "analysis choices", "technical explanation", "detection floor")


class WeakPoint(BaseModel):
    """Required when the tier is fragile: the check that pulled against the statement."""

    check: str = Field(default="", description="The check that pulled against your statement: independent "
                       "confirmation, analysis choices, technical explanation or detection floor")
    result: str = Field(default="", description="What it found, with the numbers")


def weak_point_named(f: Any) -> bool:
    """Whether a fragile finding names a check that can make it fragile."""
    check = (f.weak_point.check or "").lower()
    return any(w in check for w in WEAK_CHECKS)


class DenoiseFinding(BaseModel):
    observation: str = Field(default="", description="The observation's id (o1, o2, ...)")
    tier: Literal["robust", "fragile", "artifact", "unconfirmed"] = Field(
        default="unconfirmed", description="Rates your statement, not the original report. robust: your "
        "statement held in every check you ran; fragile: a check you ran pulled against it (name it in "
        "weak_point); artifact: the pattern occurs at the chance rate or disappears once a tested technical "
        "factor is accounted for; unconfirmed: no version of it reproduced")
    statement: str = Field(default="", description="The strongest statement that survives the checks")
    matches_original: Literal["", "yes", "partly", "no"] = Field(
        default="", description="Whether your numbers match the ones first reported. A difference is "
        "recorded here, not in the tier")
    weak_point: WeakPoint = Field(default_factory=lambda: WeakPoint())

    @field_validator("weak_point", mode="before")
    @classmethod
    def _weak_point_as_text(cls, v: Any) -> Any:
        # a model that writes the weak point as one line of text still names the check in it
        if isinstance(v, str):
            return {"check": v, "result": v}
        return v if v is not None else {}

    not_established: str = Field(default="", description="What the observation does not show")
    checks: list[DenoiseCheck] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list, description="Retrieval ids of this step's commands")


class DenoiseOut(BaseModel):
    findings: list[DenoiseFinding] = Field(default_factory=list)


class Rerun(BaseModel):
    """`contender_update: bayes`: one rerun of a test's method."""

    variant: str = Field(default="", description="What this rerun changed: the resample, or the analysis choice")
    value: str = Field(default="", description="The value it printed, as printed")
    rule: str = Field(default="", description="The id of the rule whose condition the value meets (r1, r2, ...), "
                      "or none")


class DenoiseBayesFinding(DenoiseFinding):
    reruns: list[Rerun] = Field(default_factory=list, description="For an observation from a test: each rerun of "
                                "the test's method, with the rule its value meets")


class DenoiseBayesOut(BaseModel):
    findings: list[DenoiseBayesFinding] = Field(default_factory=list)


class JudgeVerdict(BaseModel):
    finding: str = Field(default="", description="The finding's id")
    hypothesis: str = Field(default="", description="The hypothesis's id")
    relation: Literal["supports", "refutes", "neutral"] = "neutral"
    why: str = ""


class JudgeOut(BaseModel):
    verdicts: list[JudgeVerdict] = Field(default_factory=list)


SUBMIT_DENOISE = submit_tool("submit_denoise", "Submit the checked observations.", DenoiseOut)
SUBMIT_DENOISE_BAYES = submit_tool("submit_denoise", "Submit the checked observations.", DenoiseBayesOut)
SUBMIT_JUDGE = submit_tool("submit_judgement", "Submit a verdict for every finding and hypothesis.", JudgeOut)


def after_comparative(run: Any) -> bool:
    """`denoise_after_comparative: true`: a round's check runs after
    comparative analysis, not before it, so it covers candidate analysis's and
    comparative analysis's findings together and revise reads them checked."""
    return bool(run.param("denoise", False)) and bool(run.param("denoise_after_comparative", False))


def enabled(run: Any) -> bool:
    return bool(run.param("denoise", False))


def configure(run: Any) -> None:
    on = enabled(run)
    if on and run.state.attached:
        raise ValueError("sheldon: denoise judges each finding against every hypothesis; "
                         "it does not run with observations: attached")
    run.state.denoise_on = on
    if on:
        run.ctx.trace.log("denoise.on")


# -- what a hypothesis was built from ------------------------------------------------

class BuiltFrom(BaseModel):
    observation: str = Field(default="", description="The observation's id (o1, o2, ...)")
    how: str = Field(default="", description="What in that observation led to this hypothesis, exactly")


BUILT_FROM_FIELD = (
    "The observations this hypothesis was built from: each one's id and exactly what in it led to this "
    "hypothesis. These count as explained by it, not as support for it."
)

_AUGMENTED: dict[type[BaseModel], type[BaseModel]] = {}


def augment(model: type[BaseModel]) -> type[BaseModel]:
    """`model` with `built_from` on every claim (`statement` and `rationale`),
    lists of models inside augmented the same way. The same model in, the same
    class out; a model with nothing to add is returned as it is."""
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
    if "statement" in fields and "rationale" in fields and "built_from" not in fields:
        extra["built_from"] = (list[BuiltFrom], Field(default_factory=list, description=BUILT_FROM_FIELD))
    out = create_model(f"{model.__name__}WithBuiltFrom", __base__=model, **extra) if extra else model
    if out.__doc__ is None and model.__doc__:
        out.__doc__ = model.__doc__
    _AUGMENTED[model] = out
    return out


def adapt(run: Any, step: Any) -> Any:
    from dataclasses import replace  # noqa: PLC0415

    if not getattr(run.state, "denoise_on", False):
        return step
    schema = augment(step.schema)
    if schema is step.schema:
        return step
    tool = submit_tool(step.tool["name"], step.tool.get("description", ""), schema)
    return replace(step, schema=schema, tool=tool)


def link(run: Any, h: Any, items: list[Any] | None) -> list[str]:
    """Record on `h` the observations it names as built from: real ids only,
    each once. Returns the ids added."""
    s = run.state
    if not getattr(s, "denoise_on", False) or h is None:
        return []
    have = {b["observation"] for b in h.built_from}
    added = []
    for b in items or []:
        oid = str(getattr(b, "observation", None) or (b.get("observation") if isinstance(b, dict) else "") or "")
        oid = oid.strip().strip("[]").lower()
        how = str(getattr(b, "how", None) or (b.get("how") if isinstance(b, dict) else "") or "").strip()
        if oid in s.observations and oid not in have:
            h.built_from.append({"observation": oid, "how": how})
            have.add(oid)
            added.append(oid)
    if added:
        run.ctx.trace.log("denoise.built_from", round=run.round, hypothesis=h.id, observations=added)
    return added


# -- which observations to check ---------------------------------------------------

def pending(run: Any) -> list[Any]:
    """Observations not yet checked that some verdict relies on (supports or
    refutes; under `free_tests`, every answered test), those relied on by more hypotheses first, at most
    `denoise_max_findings`."""
    tested = set(_tests_of(run)) if run.param("free_tests", False) else set()  # free answers carry no verdicts
    decisive = [o for o in run.state.visible() if not o.tier
                and (o.id in tested or any(v.get("relation") in ("supports", "refutes") for v in o.verdicts.values()))]
    decisive.sort(key=lambda o: (-sum(v.get("relation") in ("supports", "refutes")
                                      for v in o.verdicts.values()), -o.round))
    return decisive[: int(run.param("denoise_max_findings", 8))]


# -- the check ---------------------------------------------------------------------

def check_step(run: Any, obs: list[Any]) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415 - run imports the stages that import this

    steps = int(run.param("denoise_probe_calls", 15))
    ids = [o.id for o in obs]
    findings = [{"id": o.id, "content": o.content, "sources": o.sources, "test": None} for o in obs]
    if not _bayes(run):
        ctx = dict(situation=run.situation(), steps=steps, findings=findings, bayes=False, reruns=0)
        return Step("denoise", ctx, DenoiseOut, SUBMIT_DENOISE, "denoise", steps=steps, require=_filed(ids))
    tests = _tests_of(run)
    for f in findings:
        t = tests.get(f["id"])
        if t is not None:
            f["test"] = {"id": t.id, "question": t.question, "method": t.method, "answer": t.answer or "?",
                         "rule": t.fired or "none",
                         "conditions": "; ".join(f"{r['id']}: {r['when']}" for r in t.rules)}
    k = int(run.param("bayes_reruns", 10))
    ctx = dict(situation=run.situation(), steps=steps, findings=findings, bayes=True, reruns=k,
               **({"free": True} if run.param("free_tests", False) else {}))
    return Step("denoise", ctx, DenoiseBayesOut, SUBMIT_DENOISE_BAYES, "denoise", steps=steps,
                require=_filed(ids, [i for i in ids if i in tests], k))


def _bayes(run: Any) -> bool:
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    return bayes.on(run)


def _tests_of(run: Any) -> dict[str, Any]:
    """Atomic tests by the observation their answer was filed as."""
    return {t.observation: t for t in run.state.atests.values() if t.observation}


WEAK_POINT_NUDGE = (
    "{ids} {verb} filed fragile, but `weak_point` names no check that pulled against your statement. Numbers "
    "that differ from the ones first reported do not count. Name the check (independent confirmation, "
    "analysis choices, technical explanation or detection floor) that went against it and what it found. "
    "Otherwise, file it robust (your statement held in every check you ran) or unconfirmed (no version of "
    "it reproduced). Then call `submit_denoise` again."
)


def _filed(ids: list[str], tested: list[str] | None = None, k: int = 0) -> handin.Require:
    """Every observation needs an entry; a fragile one needs a weak point that
    can make it fragile. The weak-point message goes back once per check call:
    a second hand-in is kept as filed (and logged, `weak_point_missing`). Under
    `contender_update: bayes`, an observation from a test (`tested`) with fewer
    than `k` reruns is sent back once too."""
    sent = False
    sent_reruns = False

    def need(out: Any) -> str | None:
        nonlocal sent, sent_reruns
        found = getattr(out, "findings", None) or []
        got = {f.observation.strip() for f in found}
        missing = [i for i in ids if i not in got]
        if missing:
            return (f"no entry for {', '.join(missing)}. Give every observation listed an entry in "
                    "`findings`, by its id, even one you could not check (tier unconfirmed).")
        weak = [f"[{f.observation.strip()}]" for f in found if f.tier == "fragile" and not weak_point_named(f)]
        if weak and not sent:
            sent = True
            return WEAK_POINT_NUDGE.format(ids=", ".join(weak), verb="is" if len(weak) == 1 else "are")
        short = [f.observation.strip() for f in found if f.observation.strip() in (tested or [])
                 and len(getattr(f, "reruns", None) or []) < k]
        if short and not sent_reruns:
            sent_reruns = True
            return (f"{', '.join(short)} {'has' if len(short) == 1 else 'have'} fewer than {k} reruns. Rerun each "
                    f"test's method {k} times (resampled samples or replicates, and other defensible analysis "
                    "choices), print each value, and give each rerun's variant, value and rule in `reruns`. Then "
                    "call `submit_denoise` again.")
        return None
    return need


_NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")


def numbers(text: str) -> set[str]:
    """The numbers in `text` worth tracing: two or more digits, commas dropped."""
    out = set()
    for m in _NUMBER.findall(text or ""):
        n = m.replace(",", "").rstrip(".")
        if sum(c.isdigit() for c in n) >= 2:
            out.add(n)
    return out


def traced(statement: str, outputs: str) -> bool:
    """Whether the statement's numbers come from the check's own commands: at
    least one of them is printed there. A statement with no such number has
    nothing to trace and passes; arithmetic on printed numbers passes as long
    as one printed number is quoted."""
    want = numbers(statement)
    if not want:
        return True
    printed = outputs.replace(",", "")
    return any(re.search(rf"(?<![\d.]){re.escape(n)}(?![\d])", printed) for n in want)


def apply_check(run: Any, out: DenoiseOut | None, retrievals: list[Any]) -> dict[str, str]:
    """File the tiers. A robust or fragile statement whose numbers no command of
    this step printed, or a check that ran no command at all, is unconfirmed."""
    s = run.state
    outputs = "\n".join(r.result.render(limit=200_000) for r in retrievals)
    own = {r.id for r in retrievals}
    tiers, downgraded, no_weak_point = {}, [], []
    for f in (out.findings if out else []):
        o = s.observations.get(f.observation.strip())
        if o is None:
            continue
        tier = f.tier
        if tier in ("robust", "fragile") and (not retrievals or not traced(f.statement, outputs)):
            tier = "unconfirmed"
            downgraded.append(o.id)
        if tier == "fragile" and not weak_point_named(f):
            no_weak_point.append(o.id)
        o.tier = tier
        o.denoised = f.statement.strip()
        o.limits = f.not_established.strip()
        o.matches_original = f.matches_original
        o.weak_point = f.weak_point.model_dump() if (f.weak_point.check or f.weak_point.result) else {}
        o.checked_by = [x for x in f.sources if x in own] or [r.id for r in retrievals]
        tiers[o.id] = tier
        if _bayes(run):
            _reliability(run, o, f, tier, outputs, bool(retrievals))
    run.ctx.trace.log("denoise.done", round=run.round, tiers=tiers, downgraded=downgraded,
                      weak_point_missing=no_weak_point, commands=len(retrievals),
                      checks={f.observation: [c.model_dump() for c in f.checks] for f in (out.findings if out else [])})
    return tiers


def _reliability(run: Any, o: Any, f: Any, tier: str, outputs: str, ran: bool) -> None:
    """`contender_update: bayes`: the test behind `o` gets r from its reruns: the share of
    `bayes_reruns` that met the fired rule with a value this check printed (under `free_tests`, that picked
    the same option), rescaled so chance
    agreement is 0; an artifact tier, or a check that ran nothing, is 0; under `bayes_robust_only` any
    tier but robust is 0."""
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    t = _tests_of(run).get(o.id)
    if t is None:
        return
    k = max(1, int(run.param("bayes_reruns", 10)))
    reruns = [x.model_dump() for x in (getattr(f, "reruns", None) or [])]
    want = re.sub(r"\s+", "", t.fired.lower())
    free = bool(run.param("free_tests", False))  # a multiple-choice rerun counts by its letter alone
    agree = sum(1 for x in reruns[:k] if want and re.sub(r"\s+", "", x["rule"].lower()) == want
                and (free or traced(x["value"], outputs)))
    r = 0.0 if tier == "artifact" or not ran or not t.fired else bayes.reliability_of(agree / k, len(t.rules))
    robust_only = bool(run.param("bayes_robust_only", False))
    if robust_only and tier != "robust":  # only a robust result moves the chances (and reaches the judge)
        r = 0.0
    t.reruns, t.agree, t.reliability = reruns, agree, round(r, 4)
    t.checks = [c.model_dump() for c in (getattr(f, "checks", None) or [])]
    run.ctx.trace.log("bayes.reliability", round=run.round, test=t.id, observation=o.id, tier=tier,
                      reruns=len(reruns), agree=agree, k=k, outcomes=len(t.rules), reliability=t.reliability,
                      **({"robust_only": True} if robust_only else {}))


# -- the judge -----------------------------------------------------------------------

def judge_pairs(run: Any) -> tuple[list[Any], list[Any]]:
    """Robust findings with a live hypothesis they have not been judged against,
    and the live hypotheses."""
    from sheldon.methods.sheldon.state import PENDING, TESTED  # noqa: PLC0415

    s = run.state
    if getattr(s, "contenders_on", False):
        # each claim's expects table already says which pieces a result is for or against
        return [], []
    live = [h for h in s.hypotheses.values() if h.status in (PENDING, TESTED)]
    findings = [o for o in s.evidence() if any(h.id not in o.judged for h in live)]
    return findings, live


def judge_step(run: Any, findings: list[Any], live: list[Any]) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    ctx = dict(situation=run.situation(),
               findings=[{"id": o.id, "statement": o.denoised or o.content, "limits": o.limits} for o in findings],
               hypotheses=[{"id": h.id, "statement": h.statement} for h in live])
    return Step("denoise_judge", ctx, JudgeOut, SUBMIT_JUDGE, "denoise_judge", steps=0, tools=False)


def apply_judge(run: Any, out: JudgeOut | None, findings: list[Any], live: list[Any]) -> int:
    """Each verdict on a checked finding replaces the one written on its raw
    reading; every pair asked about is marked judged, answered or not."""
    s, ids, fids = run.state, {h.id for h in live}, {o.id for o in findings}
    n = 0
    for v in (out.verdicts if out else []):
        o, hid = s.observations.get(v.finding.strip()), v.hypothesis.strip()
        if o is None or o.id not in fids or hid not in ids:
            continue
        if hid in o.verdicts and hid not in o.raw_verdicts:
            o.raw_verdicts[hid] = o.verdicts[hid]
        o.verdicts[hid] = {"relation": v.relation, "why": v.why}
        n += 1
    for o in findings:
        o.judged = list(dict.fromkeys([*o.judged, *ids]))
    run.ctx.trace.log("denoise.judged", round=run.round, findings=sorted(fids), hypotheses=sorted(ids),
                      verdicts=n)
    return n


# -- one pass ----------------------------------------------------------------------

async def run_pass(run: Any, where: str = "round") -> Usage:
    """Check what is pending, then judge the robust findings. Nothing when the
    switch is off or the budget is spent."""
    from sheldon.methods.sheldon.run import staged  # noqa: PLC0415

    usage = Usage()
    if not run.state.denoise_on:
        return usage
    if _bayes(run) and run.param("denoise_code_check", False):
        code_check(run)
        return usage
    obs = pending(run)
    if obs and run.ctx.budget.ok():
        asked = await staged(run, check_step(run, obs))
        usage += asked.usage
        apply_check(run, asked.parsed, asked.retrievals)
    findings, live = judge_pairs(run)
    if findings and live and run.ctx.budget.ok():
        asked = await staged(run, judge_step(run, findings, live))
        usage += asked.usage
        apply_judge(run, asked.parsed, findings, live)
    run.ctx.trace.log("denoise.pass", round=run.round, where=where, checked=[o.id for o in obs],
                      robust=[o.id for o in run.state.evidence()])
    return usage


def code_check(run: Any) -> None:
    """`denoise_code_check: true` (bayes): no check call. A test answer whose numbers its own commands printed
    (`AtomicTest.printed`) is robust with reliability `bayes_fixed_r`; any other is unconfirmed and counts for
    nothing."""
    tests, tiers = _tests_of(run), {}
    fixed = float(run.param("bayes_fixed_r", 1.0))
    for o in pending(run):
        t = tests.get(o.id)
        if t is None:
            continue
        ok = (bool(t.printed) and bool(t.fired)) or (bool(getattr(t, "score_group", "")) and bool(t.scores))
        o.tier = "robust" if ok else "unconfirmed"
        t.reliability = fixed if ok else 0.0
        tiers[o.id] = o.tier
        run.ctx.trace.log("bayes.reliability", round=run.round, test=t.id, observation=o.id, tier=o.tier,
                          reruns=0, agree=0, k=0, outcomes=len(t.rules), reliability=t.reliability, source="code")
    run.ctx.trace.log("denoise.code_check", round=run.round, tiers=tiers)


# -- what the other stages are told ------------------------------------------------

_HEAD = (
    "_Checked evidence._ Each observation is checked by a separate step that does not know the "
    "hypotheses: it re-derives the measurement, compares it with how often the same pattern occurs "
    "by chance, looks for independent confirmation, varies the analysis choices and tests technical "
    "explanations. Only observations marked robust count as evidence. Fragile, artifact, unconfirmed "
    "and not-yet-checked observations are shown but count for nothing; do not rest a hypothesis on them. "
    "A hypothesis names the observations it was built from (`built_from`). Those count as explained by "
    "it, not as support: explained findings only break ties between hypotheses with the same support, "
    "though they can still count against it. Every other robust finding, including the test of something "
    "it predicted, counts as support as usual."
)

_STAGE = {
    "explore": (
        "Propose hypotheses that explain the robust findings, including any robust finding no current "
        "hypothesis explains. A pattern marked artifact singles nothing out: do not build a hypothesis on it. "
        "For each hypothesis you propose from observations already made, list them in `built_from`, each "
        "with exactly what in it led to the hypothesis, and state at least one consequence not yet measured "
        "that would show if it is true: that is how it earns support."
    ),
    "select": (
        "Prefer hypotheses that robust findings bear on, and ones that would explain a robust finding "
        "no hypothesis explains yet."
    ),
    "candidate_analysis": (
        "Report each observation as what was measured, with its numbers and the retrieval ids. An "
        "independent check will try to reproduce it before it counts."
    ),
    "comparative_analysis": (
        "Separate the hypotheses with robust findings. When a robust finding refutes the leading "
        "hypothesis, test what would explain it; do not explain it away with a story the data has not tested."
    ),
    "exploit": (
        "Keep, refine or shelve on robust findings only. A hypothesis that a robust finding refutes needs "
        "a robust finding that explains the conflict, or a revision. When a robust finding refutes only "
        "part of a claim, keep the part that stands: refine the claim to it, or split the claim where that "
        "decision is offered, rather than shelving it whole. A refinement lists in `built_from` "
        "the observations that led to it; it also keeps its parent's. When you shelve a claim, give as its "
        "reason the finding that refutes it and the part it refutes, not a condition the whole claim would "
        "have to meet to return."
    ),
    "finalize": (
        "Choose the answer that the robust findings support. Name every robust finding your answer does "
        "not explain. Count no fragile, artifact or unconfirmed observation for any answer. Weigh support "
        "first: a hypothesis whose only backing is the findings it was built from has explained them but "
        "has not been supported."
    ),
}


def extend(run: Any, tag: str, prompt: Prompt) -> Prompt:
    if not run.state.denoise_on:
        return prompt
    stage = tag.split(".")[0]
    if stage == "finalize" and str(run.param("finalize", "ranked")) == "contenders":
        return prompt  # the checks are in the tests block
    if stage not in _STAGE:
        return prompt
    return Prompt(system=prompt.system, user=f"{prompt.user}\n\n{_HEAD}\n\n{_STAGE[stage]}")
