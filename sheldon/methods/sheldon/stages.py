"""The stages that decide: plan, explore, select, comparative analysis, exploit,
finalize.

Each stage is two functions: `*_step(run)` builds the call, and `apply_*(run,
out, retrievals)` folds its answer into the state. The mode decides how the
call is made -- on its own (`staged`) or as a turn of the round's
conversation (`session`) -- and nothing here knows which.

CandidateAnalysis is a stage of its own, in `candidate_analysis.py`: it runs as sub-agents in
both modes.
"""

from __future__ import annotations

import re

import json
from typing import Any

from sheldon.core.probes import Retrieval
from sheldon.core.types import Usage
from sheldon.methods.base import answer_format_hint
from sheldon.methods.retrievals import has_retrievals, render_retrievals
from sheldon.methods.sheldon import analyses
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.run import Run, Step
from sheldon.methods.sheldon.schemas import (
    SUBMIT_FINAL,
    SUBMIT_HYPOTHESIS,
    SUBMIT_MERGES,
    SUBMIT_REVISION,
    SUBMIT_REVISION_QUOTED,
    SUBMIT_SAME_ANSWER,
    SUBMIT_SELECTION,
    SUBMIT_CONTROLS,
    SUBMIT_SHELVE_CHECK,
    SUBMIT_VARIANTS,
    DetailVariantsOut,
    EvidenceOut,
    ExploreOut,
    ExploreRegionOut,
    FinalOut,
    HypothesisDraft,
    MergeOut,
    ObservationDraft,
    PlanOut,
    ReviseOut,
    ReviseQuotedOut,
    SameAnswerOut,
    SelectOut,
    ControlsOut,
    ShelveCheckOut,
    evidence_schema,
    explore_schema,
)
from sheldon.methods.sheldon.state import PENDING, SHELVED, TESTED
from sheldon.methods.sheldon.workspace_files import list_workspace_files, snapshot_workspace

# -- plan ---------------------------------------------------------------------


async def plan(run: Run) -> Usage:
    """Split the statement into the problem and the form of the answer. A split
    whose situation is empty, implausibly short, or without one of the
    benchmark's `kept_passages` is rejected and the whole statement stands."""
    if not run.param("plan", True):
        return Usage()
    ctx = run.ctx
    prompt = render("plan", question=run.task.question)
    res = await ctx.llm.complete(prompt.user, system=prompt.system, schema=PlanOut, tag="plan")
    ctx.budget.charge(res.usage)
    out: PlanOut | None = res.parsed
    floor = min(int(run.param("plan_min_chars", 120)), len(run.task.question))
    # Compared with whitespace collapsed, so a rewrapped passage still counts as kept.
    situation = " ".join(out.situation.split()) if out else ""
    dropped = [p for p in ctx.benchmark.kept_passages(run.task) if " ".join(p.split()) not in situation]
    ok = bool(out and len(out.situation.strip()) >= floor and not dropped)
    if ok:
        run.plan = out
    ctx.trace.log("plan", accepted=ok, dropped_passages=len(dropped),
                  requirements=list(out.requirements)[:12] if out else [])
    return res.usage


# -- the observation and finalize options ---------------------------------------

#: `observations`: `shared` (one list every stage reads) or `attached` (each observation lives only under
#: the hypothesis it judges).
OBSERVATION_MODES = ("shared", "attached")

#: How finalize is asked (`finalize`). `ranked`: the state best first -- by score, then the measured-test
#: score, then supports minus refutes -- with the observations and their verdicts, and an index of the
#: retrievals with as much content as fits. `evidence`: the task statement as the benchmark gives it, the
#: hypotheses in no order, the observations, and everything retrieved, in full.
FINALIZE_MODES = ("ranked", "evidence")

#: The most evidence, in characters, that the `evidence` finalize shows whole.
EVIDENCE_CHARS = 100_000


def _flag(run: Run, name: str, default: bool = True) -> bool:
    value = run.param(name, default)
    if not isinstance(value, bool):
        raise ValueError(f"sheldon: {name} must be true or false, not {value!r}")
    return value


def finalize_mode(run: Run) -> str:
    """The `finalize` value; raises ValueError on a value that is not in FINALIZE_MODES."""
    how = str(run.param("finalize", "ranked"))
    if how not in FINALIZE_MODES:
        raise ValueError(f"sheldon: unknown finalize {how!r}; use one of {', '.join(FINALIZE_MODES)}")
    return how


def finalize_retrievals(run: Run) -> bool:
    """`finalize_retrievals: false` shows the closing call the hypotheses and the observations only: no
    index of the run's retrievals (`ranked`) and no retrieved results (`evidence`)."""
    return _flag(run, "finalize_retrievals")


#: The rule that `named_tool_rule: true` adds to the candidate analysis and comparative analysis prompts.
NAMED_TOOL_RULE = (
    "If the task names a tool or package, install it and run it before you write an approximation of it. "
    "Try micromamba with the bioconda and conda-forge channels, and install into the shared workspace so that "
    "later sessions can reuse it, for example: micromamba create -y -p $SHELDON_WORKSPACE/envs/<tool> "
    "-c bioconda -c conda-forge <tool>. A failed pip install is not enough. If the tool cannot run, record "
    "the commands that you tried and the reason. Do not present an approximation as the output of the tool."
)


def named_tool_rule(run: Run) -> str:
    """The rule text under `named_tool_rule: true`, else an empty string."""
    return NAMED_TOOL_RULE if _flag(run, "named_tool_rule", False) else ""


def workspace_file_list(run: Run) -> str:
    """Under `workspace_file_list: true`, the files that the shared workspace holds now and did not hold at
    the run's snapshot, made fresh at each call; else an empty string. A call before any snapshot takes it."""
    if not _flag(run, "workspace_file_list", False):
        return ""
    if run.workspace_snapshot is None:
        run.workspace_snapshot = snapshot_workspace(run.workspace())
    return list_workspace_files(run.workspace(), run.workspace_snapshot)


def configure_options(run: Run) -> None:
    """Check `observations`, `observation_regions`, `finalize`, `finalize_retrievals`, `named_tool_rule` and
    `workspace_file_list`, and stamp `observations` and `observation_regions` on the state. `observations: attached` also turns the observation map off. Called after any resume, which replaces the state. A value outside the allowed
    ones raises, so that a typo cannot run the default method under the name of another."""
    how = str(run.param("observations", "shared"))
    if how not in OBSERVATION_MODES:
        raise ValueError(f"sheldon: observations must be one of {', '.join(OBSERVATION_MODES)}, not {how!r}")
    regions = _flag(run, "observation_regions")
    finalize_mode(run)
    finalize_retrievals(run)
    named_tool_rule(run)
    if _flag(run, "workspace_file_list", False):
        # Every stage session starts after this call, so no session has written yet.
        run.workspace_snapshot = snapshot_workspace(run.workspace())
    if how == "attached" and switch_text(run.param("measured_tests", "off")) != "off":
        raise ValueError("sheldon: measured_tests files one observation under several hypotheses and shows "
                         "the shared list; it cannot run with observations: attached")
    if finalize_mode(run) == "evidence" and measured_final_mode(run) != "off":
        raise ValueError("sheldon: finalize: evidence does not show the measured tests; "
                         "use measured_final: off")
    run.state.attached = how == "attached"
    # An observation map is a map of what is shared; attached observations have no region.
    run.state.o_space = regions and not run.state.attached
    if run.state.attached or not regions:
        run.ctx.trace.log("options", observations=how, observation_regions=regions)


def spaces(run: Run) -> tuple[str, ...]:
    """The maps the run keeps: both, or the hypothesis map alone under `observation_regions: false`."""
    return ("h", "o") if run.state.o_space else ("h",)


# -- explore ------------------------------------------------------------------


def _stagnating(run: Run) -> bool:
    return run.state.stagnating(int(run.param("stagnation_rounds", 2)))


def eligible(run: Run) -> list:
    return run.state.eligible(run.round, int(run.param("set_aside_cooldown", 3)), _stagnating(run))


def region_limit(run: Run) -> int | None:
    """`max_regions` per space, or None for no cap. Stamped on the state so
    every place that files an item under a region sees the same cap."""
    raw = run.param("max_regions", 10)
    limit = None if raw in (None, 0, "", False) else int(raw)
    run.state.region_limit = limit
    return limit


def merge_needed(run: Run) -> list[str]:
    """The spaces whose map is full, so explore could not open a region."""
    region_limit(run)
    return [space for space in spaces(run) if run.state.full(space)]


def merge_step(run: Run, spaces: list[str]) -> Step:
    """One call before explore, with the model's whole attention on the map:
    which regions have turned out to mean the same thing, or gone nowhere,
    and what to fold them into. The model decides what merges; the harness
    only applies it and keeps the history."""
    s = run.state
    ctx = dict(
        run.base_context(), spaces=spaces, limit=s.region_limit, o_space=s.o_space,
        h_regions=s.render_regions("h"), o_regions=s.render_regions("o"),
        hypotheses=s.render_hypotheses(), observations=s.render_observations(),
    )
    return Step("merge_regions", ctx, MergeOut, SUBMIT_MERGES, "merge",
                steps=int(run.param("merge_probe_calls", 0)))


def apply_merge(run: Run, out: MergeOut | None, spaces: list[str]) -> dict[str, Any]:
    s, r = run.state, run.round
    merged, refused = [], []
    for d in (out.merges if out else []):
        ok, why = s.merge_regions(d.space, d.members, d.name, d.axis, d.description, d.why, r)
        (merged if ok else refused).append(f"{d.space}: {why}")
    still_full = [space for space in spaces if s.full(space)]
    result = dict(round=r, merged=merged, refused=refused, still_full=still_full)
    run.ctx.trace.log("merge.done", **result)
    return result


def explore_step(run: Run) -> Step:
    s, first = run.state, run.round == 1
    region_limit(run)
    n = int(run.param("n_initial", 5) if first else run.param("n_explore", 3))
    map_regions = n
    if explore_independent(run):
        n = 0
    ctx = dict(
        run.base_context(), first=first, n=n, map_regions=map_regions, limit=s.region_limit, o_space=s.o_space,
        rules=list(run.param("explore_rules_round1", []) or []) if first else [],
        analysed=analyses.seeded_statements(run) if first else [],
        full=[space for space in spaces(run) if s.full(space)],
        h_regions=s.render_regions("h"), o_regions=s.render_regions("o"),
        hypotheses=s.render_hypotheses(), observations=s.render_observations(),
        evidence=s.render_evidence(s.tested_by_round.get(run.round - 1, [])),
        eligible="\n".join(s.render_hypothesis(h) for h in eligible(run)),
        distinct="\n".join(s.render_hypothesis(h) for h in s.distinct_on_parts()
                           if h not in eligible(run)),
    )
    return Step("explore", ctx, *explore_schema(s.o_space), "explore",
                steps=int(run.param("explore_probe_calls", 8)))


def given_explore(run: Run) -> ExploreOut | None:
    """`resume_explore_statements` ({task id: [statement, ...]}): in the first round after a `resume_from`
    restore, these statements are the round's explore output and no explore call is made. None otherwise."""
    given = run.param("resume_explore_statements", None) or {}
    if not given:
        return None
    statements = [str(s).strip() for s in given.get(run.task.id, []) if str(s).strip()]
    if not statements or not getattr(run, "resumed", 0) or run.round != run.resumed + 1:
        return None
    run.ctx.trace.log("explore.given", round=run.round, statements=len(statements))
    return ExploreOut(hypotheses=[HypothesisDraft(statement=s) for s in statements])


def explore_independent(run: Run) -> bool:
    """`explore_independent`: in round 1 the explore call only maps, and each hypothesis comes from its own
    call that sees one region and not the other proposals."""
    return run.round == 1 and bool(run.param("explore_independent", False))


def explore_region_picks(run: Run) -> list[str]:
    """The hypothesis regions that the independent calls get, in map order, one per round-1 hypothesis; a map
    with fewer regions than hypotheses gives some regions more than one call."""
    names = list(run.state.regions("h"))
    n = int(run.param("n_initial", 5))
    return [names[i % len(names)] for i in range(n)] if names else []


def explore_region_step(run: Run, name: str) -> Step:
    r = run.state.regions("h")[name]
    text = f"{r.name} (axis: {r.axis})" + (f": {r.description}" if r.description.strip() else "")
    ctx = dict(run.base_context(), region=text, observations=run.state.render_observations())
    return Step("explore_region", ctx, ExploreRegionOut, SUBMIT_HYPOTHESIS, "explore_region",
                steps=int(run.param("explore_region_probe_calls", 6)))


def apply_explore_region(run: Run, name: str, out: ExploreRegionOut | None) -> str | None:
    """File the call's hypothesis in its region. Returns its id, or None for an empty or duplicate claim."""
    d = out.hypothesis if out else None
    h = run.state.add(d.statement, d.rationale, name, run.round) if d is not None else None
    return h.id if h else None


def blind_explore_on(run: Run) -> bool:
    """`blind_explore_slot`: from round 2, one more hypothesis per round from a call that sees the task, the
    statements already proposed and the observations without verdicts; it is tested beside select's choice."""
    return bool(run.param("blind_explore_slot", False)) and run.round >= 2


def explore_blind_step(run: Run) -> Step:
    s = run.state
    ctx = dict(run.base_context(),
               proposed="\n".join(f"- {h.statement}" for h in s.hypotheses.values()) or "(none)",
               facts="\n".join(f"- {o.content}" for o in s.observations.values()) or "(none yet)")
    return Step("explore_blind", ctx, ExploreRegionOut, SUBMIT_HYPOTHESIS, "explore_blind",
                steps=int(run.param("explore_blind_probe_calls", 6)))


def apply_explore_blind(run: Run, out: ExploreRegionOut | None) -> str | None:
    """File the blind call's hypothesis. Returns its id, or None for an empty or duplicate claim."""
    d = out.hypothesis if out else None
    h = run.state.add(d.statement, d.rationale, "", run.round) if d is not None else None
    run.ctx.trace.log("explore_blind.done", round=run.round, hypothesis=h.id if h else None,
                      statement=(d.statement if d else "")[:300])
    return h.id if h else None


def apply_explore(run: Run, out: ExploreOut | None, _retrievals: list[Retrieval]) -> dict[str, Any]:
    s, r = run.state, run.round
    out = out or ExploreOut()
    regions: dict[str, list[str]] = {"added": [], "folded": [], "full": []}
    replaced = []
    for space, drafts in (("h", out.hypothesis_regions), ("o", getattr(out, "observation_regions", []))):
        for d in (drafts if space in spaces(run) else []):
            if d.replaces_axis.strip() and d.axis.strip():
                if s.replace_axis(space, d.replaces_axis, d.axis):
                    replaced.append(f"{d.replaces_axis}->{d.axis}")
            verdict = s.add_region(space, d.axis, d.name, d.description, r)
            if verdict in regions:
                regions[verdict].append(f"{space}: {d.name}")
    added, dupes = [], []
    for d in out.hypotheses:
        h = s.add(d.statement, d.rationale, d.region, r)
        (added if h else dupes).append(h.id if h else d.statement[:80])
    allowed = {h.id for h in eligible(run)}
    revived, refused = [], []
    for hid in out.revive:
        h = s.hypotheses.get(hid.strip())
        if h is not None and h.id in allowed:
            s.revive(h, r)
            revived.append(h.id)
        else:
            refused.append(hid)
    result = dict(round=r, added=added, duplicates=dupes, revived=revived, revive_refused=refused,
                  regions_added=regions["added"], regions_folded=regions["folded"],
                  regions_refused_full=regions["full"], axes_replaced=replaced,
                  unplaced={space: s.unplaced(space) for space in ("h", "o")})
    run.ctx.trace.log("explore.done", **result)
    return result


# -- select -------------------------------------------------------------------


def select_needed(run: Run) -> bool:
    """From round `select_from_round` (default 2) select chooses when there are
    more candidates than slots; earlier rounds test everything explore opened.
    Kept hypotheses never take a slot."""
    return (run.round >= int(run.param("select_from_round", 2))
            and len(run.state.of(PENDING)) > int(run.param("select_k", 5)))


def select_step(run: Run) -> Step:
    s = run.state
    ctx = dict(
        run.base_context(), k=int(run.param("select_k", 5)),
        h_regions=s.render_regions("h"),
        candidates=s.render_hypotheses((PENDING,)), kept=s.render_hypotheses((TESTED,)),
        observations=s.render_observations(),
    )
    return Step("select", ctx, SelectOut, SUBMIT_SELECTION, "select", steps=int(run.param("select_probe_calls", 2)))


def apply_select(run: Run, out: SelectOut | None) -> list[str]:
    """Keep what was chosen, capped; shelve every other candidate. A choice that
    names no candidate falls back to the newest ones."""
    s, k = run.state, int(run.param("select_k", 5))
    pending = s.of(PENDING)
    ids = {h.id for h in pending}
    chosen = [hid for hid in dict.fromkeys(out.chosen if out else []) if hid in ids][:k]
    by = "model"
    if not chosen:
        chosen, by = [h.id for h in sorted(pending, key=lambda h: -h.born)][:k], "fallback"
    restored = []
    for h in pending:
        if h.id not in chosen:
            s.shelve(h, f"not selected in round {run.round}", run.round)
            if restore_refined_parent_on(run) and (parent := restored_parent(s, h)) is not None:
                restored.append(parent.id)
    run.ctx.trace.log("select.done", round=run.round, chosen=chosen, by=by, restored=restored,
                      reasoning=(out.reasoning if out else "")[:600])
    return chosen


def restore_refined_parent_on(run: Run) -> bool:
    """`restore_refined_parent`: a parent shelved behind a refinement that select drops untested is kept again."""
    return bool(run.param("restore_refined_parent", False))


def restored_parent(s, child):
    """The parent that was shelved only because of `child`, set back to tested; None when there is none.
    The parent's shelving stood on a test of the child, and an unselected child is never tested."""
    parent = s.hypotheses.get(child.parent or "")
    if parent is None or parent.status != SHELVED or parent.reason != f"refined into {child.id}":
        return None
    parent.status, parent.reason, parent.touched = TESTED, f"kept: refinement {child.id} was not selected", child.touched
    return parent


# -- detail variants ---------------------------------------------------------------------


def detail_variants_count(run: Run) -> int:
    """`detail_variants` n: from round 2, n variants of the leading kept hypothesis join the round's tests."""
    return max(0, int(run.param("detail_variants", 0)))


def variants_leader(run: Run):
    """The best-ranked hypothesis that is kept (tested and not shelved), or None."""
    return next((h for h in run.state.ranked() if h.status == TESTED), None)


def detail_variants_step(run: Run, leader) -> Step:
    """One call with no tools: variants of `leader` that each change one detail of the answer."""
    question, hint = final_question(run)
    ctx = dict(question=question, answer_hint=hint, n=detail_variants_count(run),
               leader=run.state.render_hypothesis(leader), evidence=run.state.render_evidence([leader.id]),
               others=run.state.render_hypotheses((PENDING, TESTED)))
    return Step("detail_variants", ctx, DetailVariantsOut, SUBMIT_VARIANTS, "detail_variants", steps=1,
                allow_search=False)


def apply_detail_variants(run: Run, out: DetailVariantsOut | None, leader) -> list[str]:
    """File each variant as a pending refinement of `leader`; returns the new ids, at most n."""
    ids: list[str] = []
    for v in (out.variants if out else []):
        if len(ids) >= detail_variants_count(run):
            break
        h = run.state.refine(leader, v.statement, f"variant of {leader.id} that changes: {v.detail.strip()}",
                             run.round)
        if h is not None:
            ids.append(h.id)
    run.ctx.trace.log("detail_variants.done", round=run.round, leader=leader.id, filed=ids,
                      reasoning=(out.reasoning if out else "")[:600])
    return ids


# -- comparative analysis ----------------------------------------------------------------


def resumed_targets(run: Run) -> list[str]:
    """What the first round after a resume tests when nothing is pending.

    A finished run leaves no pending claim -- every one is tested or shelved --
    so a continuation depends on explore proposing something new, and explore is
    looking at the table it wrote last time: its proposals can all fold as
    duplicates and the round end `nothing_to_test`. The claims that earned their
    place are the ranked leaders, and a local loop starts from the hypothesis's
    own artifact, so re-testing them continues the work rather than restating
    it. Only the first resumed round: after that a dry round means
    what it has always meant.
    """
    if not run.resumed or run.round != run.resumed + 1:
        return []
    k = int(run.param("select_k", 5))
    chosen = [h.id for h in run.state.ranked()[:k] if h.artifact]
    run.ctx.trace.log("resume.targets", round=run.round, chosen=chosen)
    return chosen


def comparative_analysis_step(run: Run) -> Step:
    s = run.state
    ctx = dict(
        run.base_context(), o_regions=s.render_regions("o"), o_space=s.o_space,
        hypotheses=s.render_hypotheses((TESTED,)), observations=s.render_observations(),
        named_tool_rule=named_tool_rule(run), workspace_files=workspace_file_list(run),
    )
    return Step("comparative_analysis", ctx, *evidence_schema(s.o_space), "comparative_analysis",
                steps=int(run.param("comparative_analysis_probe_calls", 10)))


def file_observations(run: Run, drafts: list[ObservationDraft], retrievals: list[Retrieval],
                      origin: str, default_hypothesis: str = "") -> list[str]:
    """File a stage's observations; one that cites nothing is taken to rest on
    the stage's own retrievals, and a verdict naming no hypothesis is on
    `default_hypothesis` where there is one. Under `observations: attached` a finding judged against
    several hypotheses is filed once per hypothesis, and one with no verdict goes to `default_hypothesis`
    or is dropped; both are logged."""
    own = [r.id for r in retrievals]
    filed = []
    split = dropped = 0
    for d in drafts:
        verdicts = []
        for v in d.verdicts:
            hid = v.hypothesis.strip() or default_hypothesis
            verdicts.append({"hypothesis": hid, "relation": v.relation, "why": v.why})
        found, extra = run.state.observe_all(d.content, getattr(d, "region", ""),
                                             [x for x in d.sources if x.strip()] or own,
                                             run.round, origin, verdicts, owner=default_hypothesis)
        split += extra
        dropped += not found and bool(d.content.strip())
        filed += [o.id for o in found]
    if run.state.attached and (split or dropped):
        run.ctx.trace.log("observe.attached", round=run.round, origin=origin, drafts=len(drafts),
                          filed=len(filed), split_copies=split, dropped=dropped)
    return filed


def apply_comparative_analysis(run: Run, out: EvidenceOut | None, retrievals: list[Retrieval]) -> list[str]:
    filed = file_observations(run, (out.observations if out else []), retrievals, "global_test")
    run.ctx.trace.log("comparative_analysis.done", round=run.round, observations=filed,
                      summary=(out.summary if out else "")[:600])
    return filed


# -- denoise -------------------------------------------------------------------

#: The text appended to an observation's content once its control has run.
CONTROL_TAG = " [control: "


def denoise_mode(run: Run) -> str:
    """`denoise`: off, tag (each controlled observation states its control result) or demote (also a
    not-robust observation supports and refutes nothing)."""
    mode = switch_text(run.param("denoise", "off"))
    if mode not in ("off", "tag", "demote"):
        raise ValueError(f"sheldon: unknown denoise {mode!r}; use off, tag or demote")
    return mode


def denoise_targets(run: Run) -> list[str]:
    """This round's observations that support or refute a hypothesis and have no control yet, at most
    `denoise_max_observations`, in the order filed."""
    cap = int(run.param("denoise_max_observations", 8))
    out = [o.id for o in run.state.observations.values()
           if o.round == run.round and CONTROL_TAG not in o.content
           and any(v.get("relation") in ("supports", "refutes") for v in o.verdicts.values())]
    return out[:cap]


def denoise_step(run: Run, targets: list[str]) -> Step:
    s = run.state
    hids = {h for oid in targets for h in s.observations[oid].verdicts}
    ctx = dict(run.base_context(), workspace_files=workspace_file_list(run),
               hypotheses="\n".join(s.render_hypothesis(s.hypotheses[h]) for h in hids if h in s.hypotheses) or "(none)",
               observations="\n".join(s.render_observation(s.observations[o]) for o in targets))
    return Step("denoise_controls", ctx, ControlsOut, SUBMIT_CONTROLS, "denoise_controls",
                steps=int(run.param("denoise_probe_calls", 12)))


def apply_denoise(run: Run, out: ControlsOut | None, targets: list[str]) -> dict[str, str]:
    """Tag each target that has a control result; under `demote` a not-robust one has every support and
    refute turned to neutral. Returns observation id -> result. A failed call changes nothing."""
    demote = denoise_mode(run) == "demote"
    results: dict[str, str] = {}
    for c in (out.controls if out else []):
        oid = c.observation.strip()
        o = run.state.observations.get(oid)
        if oid not in targets or oid in results or o is None:
            continue
        results[oid] = c.result
        words = {"robust": "robust", "not_robust": "not robust", "no_control": "none applies"}[c.result]
        o.content = f"{o.content}{CONTROL_TAG}{words}" + (f"; {c.detail.strip()}" if c.detail.strip() else "") + "]"
        if demote and c.result == "not_robust":
            for v in o.verdicts.values():
                if v.get("relation") in ("supports", "refutes"):
                    v["why"] = f"(control not robust; was {v['relation']}) {v.get('why', '')}".strip()
                    v["relation"] = "neutral"
    run.ctx.trace.log("denoise.done", round=run.round, targets=targets, results=results,
                      demoted=demote and sum(r == "not_robust" for r in results.values()))
    return results


# -- round check ---------------------------------------------------------------


def round_check_step(run: Run, answer: str) -> Step:
    s = run.state
    ctx = dict(
        run.base_context(), answer=answer or "(no interim answer)", o_regions=s.render_regions("o"),
        o_space=s.o_space, hypotheses=s.render_hypotheses((TESTED, SHELVED)), observations=s.render_observations(),
    )
    return Step("round_check", ctx, *evidence_schema(s.o_space), "round_check",
                steps=int(run.param("round_check_probe_calls", 10)))


def apply_round_check(run: Run, out: EvidenceOut | None, retrievals: list[Retrieval]) -> list[str]:
    filed = file_observations(run, (out.observations if out else []), retrievals, "round_check")
    run.ctx.trace.log("round_check.done", round=run.round, observations=filed,
                      summary=(out.summary if out else "")[:600])
    return filed


# -- exploit -------------------------------------------------------------------


def exploit_step(run: Run) -> Step:
    s = run.state
    ctx = dict(run.base_context(), hypotheses=s.render_hypotheses((TESTED,)),
               observations=s.render_observations(), attached=s.attached,
               evidence=s.render_evidence([h.id for h in s.of(TESTED)]),
               measured=s.render_measured() if measured_on(run) else "",
               shelve_guard=bool(run.param("exploit_shelve_guard", False)), shelve_quote=shelve_quote_on(run))
    schema, tool = (ReviseQuotedOut, SUBMIT_REVISION_QUOTED) if shelve_quote_on(run) else (ReviseOut, SUBMIT_REVISION)
    return Step("exploit", ctx, schema, tool, "exploit", steps=int(run.param("exploit_probe_calls", 4)))


def shelve_check_on(run: Run) -> bool:
    return bool(run.param("exploit_shelve_check", False))


def proposed_shelves(out: ReviseOut | None) -> list[str]:
    return [op.hypothesis.strip() for op in (out.ops if out else []) if op.op == "shelve"]


def shelve_check_step(run: Run, hids: list[str]) -> Step | None:
    """One call with no tools that types every refuting observation of the claims exploit wants to shelve;
    None when none of them has a refuting observation."""
    s = run.state
    blocks = []
    for hid in hids:
        h = s.hypotheses.get(hid)
        if h is None:
            continue
        lines = [f"- [{o.id}] {o.content}" + (f" -- {o.verdicts[hid]['why']}" if o.verdicts[hid].get("why") else "")
                 for o in s.observations.values()
                 if o.verdicts.get(hid, {}).get("relation") == "refutes"]
        if lines:
            blocks.append(f"Claim [{hid}]: {h.statement}\n" + "\n".join(lines))
    if not blocks:
        return None
    ctx = dict(situation=run.situation(), claims="\n\n".join(blocks))
    return Step("shelve_check", ctx, ShelveCheckOut, SUBMIT_SHELVE_CHECK, "shelve_check", steps=2, allow_search=False)


def claim_check(out: ShelveCheckOut | None, hid: str) -> ShelveCheckOut | None:
    """A one-claim check answer with every refute assigned to that claim."""
    if out is None:
        return None
    return ShelveCheckOut(refutes=[k.model_copy(update={"hypothesis": hid}) for k in out.refutes])


def merged_checks(parts: list[ShelveCheckOut | None]) -> ShelveCheckOut | None:
    """The refute kinds of several check calls as one answer; None when any call gave no answer."""
    if any(p is None for p in parts):
        return None
    return ShelveCheckOut(refutes=[k for p in parts for k in p.refutes])


def apply_shelve_check(run: Run, out: ReviseOut | None, checked: ShelveCheckOut | None) -> list[str]:
    """`exploit_shelve_check`: a proposed shelve stands only if at least one refuting observation contradicts the
    claim itself; the others become keeps. Returns the ids turned to keep. A failed check call changes nothing."""
    hids = proposed_shelves(out)
    if not hids or out is None:
        return []
    if checked is None and any(run.state.observations[o].verdicts.get(h, {}).get("relation") == "refutes"
                               for h in hids for o in run.state.observations):
        return []
    own = {k.hypothesis.strip() for k in (checked.refutes if checked else []) if k.kind == "contradicts_claim"}
    kept = [h for h in hids if h not in own]
    for op in out.ops:
        if op.op == "shelve" and op.hypothesis.strip() in kept:
            op.op = "keep"
            op.rationale = f"(shelve check: no refute contradicts the claim itself) {op.rationale}"
    run.ctx.trace.log("exploit.shelve_check", round=run.round, proposed=hids, kept=kept,
                      kinds=[k.model_dump() for k in (checked.refutes if checked else [])][:60])
    return kept


def shelve_quote_on(run: Run) -> bool:
    return bool(run.param("exploit_shelve_quote", False))


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:[.'-][a-z0-9]+)*", text.lower())


def quotes_statement(quote: str, statement: str, min_words: int = 2) -> bool:
    """Whether `quote` is a run of at least `min_words` consecutive words of `statement`, case and
    punctuation ignored."""
    q, st = _words(quote), _words(statement)
    if len(q) < min_words:
        return False
    return any(st[i:i + len(q)] == q for i in range(len(st) - len(q) + 1))


def switch_text(value: Any) -> str:
    """A mode parameter as text. YAML reads a bare `off` or `no` as false, so false and None are `off`."""
    return "off" if value is False or value is None else str(value)


def measured_on(run: Run) -> bool:
    return switch_text(run.param("measured_tests", "off")) != "off"


MEASURED_DECISION_SIZE = 5


#: The final call's instruction per `measured_final` value that makes a decision. `harness`: the answer is the
#: first listed hypothesis that names a complete answer. `harness_claims`: the answer keeps every claim of the
#: listed hypotheses, the higher one wins a conflict, and the parts that they do not state come from the rest
#: of the investigation, so a question with many parts does not lose the parts settled in earlier tests.
MEASURED_DECISION_RULES = {
    "harness": (
        "Give the answer of the first hypothesis in this list that names a complete answer to the question, in "
        "the required format. A hypothesis that states only a method, a check or a property of the data names no "
        "answer: pass over it. Do not choose a hypothesis lower in the list when one above it names an answer, and "
        "do not choose a hypothesis that is not in the list."),
    "harness_claims": (
        "The answer must agree with every claim that the hypotheses in this list state. Where two of them "
        "conflict, the one higher in the list wins. Where the question asks for more than these hypotheses state, "
        "take the other parts from the best-supported hypotheses and observations below, but not from a claim "
        "that a measured test refuted. A hypothesis that states only a method, a check or a property of the data "
        "gives no part of the answer."),
}


#: `off`: the final call gets no measured section. `advice`: the measured section and no decision.
MEASURED_FINAL_MODES = ("off", "advice", *MEASURED_DECISION_RULES)


def measured_final_mode(run: Run) -> str:
    """The `measured_final` value; raises ValueError on a value that is not in MEASURED_FINAL_MODES."""
    mode = switch_text(run.param("measured_final", "off"))
    if mode not in MEASURED_FINAL_MODES:
        raise ValueError(f"sheldon: unknown measured_final {mode!r}; use one of {', '.join(MEASURED_FINAL_MODES)}")
    return mode


def measured_decision(run: Run) -> tuple[str, list[str]]:
    """Under a `measured_final` value of MEASURED_DECISION_RULES, the instruction that ties the answer to the
    hypotheses in measured-test order, and the ids listed; empty when no hypothesis has more counted predictions
    that held than failed."""
    rule = MEASURED_DECISION_RULES.get(measured_final_mode(run))
    if rule is None:
        return "", []
    s = run.state
    order = s.measured_order(last_test_only=int(run.param("measured_defenders", 0)) > 0)[:MEASURED_DECISION_SIZE]
    if not order:
        return "", []
    listed = []
    for h in order:
        held, failed = s.measured_counts(h.id)
        listed.append(f"{len(listed) + 1}. [{h.id}] {h.statement}  (score {s.measured_score(h.id):.2f}: "
                      f"{held} held, {failed} did not)")
    text = "The measured tests rank these hypotheses, best first:\n" + "\n".join(listed) + "\n" + rule
    return text, [h.id for h in order]


def apply_exploit(run: Run, out: ReviseOut | None) -> dict[str, list[str]]:
    """One decision per tested hypothesis; one the stage left out is kept.
    A refinement is a sibling and the parent is shelved behind it, so it can
    still be recovered and still ranks at the end."""
    s, r = run.state, run.round
    done: dict[str, list[str]] = {"keep": [], "repair": [], "refine": [], "shelve": []}
    decided = set()
    # The measured-test leaders stay live: their predictions held under a measurement that code checked.
    protected = {h.id for h in s.measured_leaders()} if measured_on(run) else set()
    for op in (out.ops if out else []):
        h = s.hypotheses.get(op.hypothesis.strip())
        if h is None or h.status != TESTED or h.id in decided:
            continue
        decided.add(h.id)
        kind = op.op
        if kind == "repair" and not run.executable():
            kind = "keep"
        if kind == "repair":
            s.request_repair(h, op.rationale or "repair requested", r)
        elif kind == "refine":
            child = s.refine(h, op.statement, op.rationale, r)
            leader = s.leader()
            if child is None:
                kind = "keep"
            elif (leader is None or leader.id != h.id) and h.id not in protected:
                # The leader stays live beside its refinement, which has to beat it.
                s.shelve(h, f"refined into {child.id}", r)
        elif kind == "shelve" and s.leader() is not None and s.leader().id == h.id:
            # The run's best stays live: shelving it leaves the next round
            # nothing to build on.
            kind = "keep"
            run.ctx.trace.log("exploit.kept_leader", round=r, hypothesis=h.id, rationale=op.rationale[:300])
        elif kind == "shelve" and h.id in protected:
            kind = "keep"
            run.ctx.trace.log("exploit.kept_measured_leader", round=r, hypothesis=h.id, rationale=op.rationale[:300])
        elif kind == "shelve" and shelve_quote_on(run) and not quotes_statement(getattr(op, "contradicted", ""),
                                                                                 h.statement):
            # The shelve names no words of the claim that the evidence contradicts, so nothing in the claim failed.
            kind = "keep"
            run.ctx.trace.log("exploit.kept_no_quote", round=r, hypothesis=h.id,
                              contradicted=str(getattr(op, "contradicted", ""))[:300], rationale=op.rationale[:300])
        elif kind == "shelve":
            s.shelve(h, op.rationale or "shelved by revise", r)
        done[kind].append(h.id)
    done["keep"] += [h.id for h in s.of(TESTED) if h.id not in decided]
    run.ctx.trace.log("exploit.done", round=r, **done)
    run.exploit_decisions = done
    return done


# -- finalize -----------------------------------------------------------------


def final_question(run: Run) -> tuple[str, str]:
    """The task text that finalize answers, and the answer format hint."""
    question = run.situation()
    deliverable, hint = run.deliverable(), answer_format_hint(run.ctx)
    if deliverable and deliverable.strip() != hint.strip():
        question = f"{question}\n\n{deliverable}"
    return question, hint


def same_answer_step(run: Run, earlier: str, later: str) -> Step:
    """One call with no tools: whether two interim answers give the same final answer to the task."""
    question, hint = final_question(run)
    ctx = dict(question=question, answer_hint=hint, earlier=earlier, later=later)
    return Step("same_answer", ctx, SameAnswerOut, SUBMIT_SAME_ANSWER, "same_answer", steps=1, allow_search=False)


def final_step(run: Run) -> Step:
    if finalize_mode(run) == "evidence":
        return final_evidence_step(run)
    s = run.state
    question, hint = final_question(run)
    record = run.record()
    ranked = s.ranked()
    ctx = dict(
        run.base_context(), question=question, answer_hint=hint, requirements=run.requirements(),
        hypotheses="\n".join(s.render_hypothesis(h) for h in ranked) or s.render_hypotheses((PENDING, TESTED, SHELVED)),
        observations=s.render_observations(),
        # Attached: the closing call sees only the evidence on the hypotheses, so the run's retrieval record
        # goes. `finalize_retrievals: false` leaves it out of the ranked closing call too.
        retrievals=(render_retrievals(record)
                    if has_retrievals(record) and not s.attached and finalize_retrievals(run) else ""),
        show_retrievals=finalize_retrievals(run) and not s.attached,
        measured=s.render_measured() if measured_final_mode(run) != "off" else "",
        check_report=getattr(run, "check_report", ""),
    )
    ctx["required_answer"], listed = measured_decision(run)
    if listed:
        run.ctx.trace.log("measured.decision", listed=listed,
                          scores={hid: s.measured_score(hid) for hid in listed})
    return Step("finalize", ctx, FinalOut, SUBMIT_FINAL, "finalize",
                steps=int(run.param("finalize_probe_calls", 6)), required=True)


def final_evidence_step(run: Run) -> Step:
    """Finalize from the evidence, with nothing ranked.

    The task is the statement a direct baseline is asked (the question and the benchmark's answer format,
    verbatim), then the hypotheses in the order they were proposed -- statements only, no status, counts or
    verdicts -- then what the investigation filed, content only, in the order filed (a verdict names a
    hypothesis by an id that this list does not show), then every distinct result the run retrieved.
    Under `observations: attached`, each hypothesis comes with what was filed on it, and nothing else.
    """
    s = run.state
    task = f"{run.task.question}\n\n{answer_format_hint(run.ctx)}".strip()
    if s.attached:
        blocks = [s.render_attached_plain(h) for h in s.hypotheses.values() if h.statement.strip()]
        evidence = "\n".join(blocks) or "(no hypotheses)"
        run.ctx.trace.log("finalize.context", how="evidence-attached", hypotheses=len(blocks),
                          observations=len(s.observations), chars=len(evidence))
        ctx = dict(run.base_context(), task=task, evidence=evidence, hypotheses="", observations="",
                   attached=True)
        return Step("finalize_evidence", ctx, FinalOut, SUBMIT_FINAL, "finalize",
                    steps=int(run.param("finalize_probe_calls", 6)), required=True)
    statements = [h.statement.strip() for h in s.hypotheses.values() if h.statement.strip()]
    observations = [o.content.strip() for o in s.observations.values() if o.content.strip()]
    shown = finalize_retrievals(run)
    evidence, stats = render_retrieved(run) if shown else ("", {"results": 0, "retrievals": "off"})
    run.ctx.trace.log("finalize.context", how="evidence", hypotheses=len(statements),
                      observations=len(observations), **stats)
    ctx = dict(run.base_context(), task=task, evidence=evidence,
               hypotheses="\n".join(f"- {x}" for x in statements),
               observations="\n".join(f"- {x}" for x in observations), show_retrievals=shown)
    return Step("finalize_evidence", ctx, FinalOut, SUBMIT_FINAL, "finalize",
                steps=int(run.param("finalize_probe_calls", 6)), required=True)


def _probe_names(spec: Any) -> set[str]:
    """The names in a `probes` param: names, or {name: kwargs} objects."""
    out = set()
    for item in spec or []:
        if isinstance(item, str):
            out.add(item)
        elif isinstance(item, dict):
            out.update(str(k) for k in item)
    return out


def _call(name: str, arguments: dict[str, Any]) -> str:
    args = ", ".join(f"{k}={json.dumps(v, default=str, ensure_ascii=False)}"
                     for k, v in sorted(arguments.items()))
    return f"{name}({args})"


def render_retrieved(run: Run) -> tuple[str, dict[str, int]]:
    """Every distinct result the run retrieved, in full, and counts of what was left out.

    Only the task's own tools: the generic probes that the config adds to every run (`probes` -- the shell,
    the web) are left out, since what an agent ran in a shell is not the task's record. Failed calls are
    left out and a result seen before is shown once. Results are grouped by tool, in the order the
    benchmark offers its tools, and in the order retrieved within a tool. `EVIDENCE_CHARS` bounds the
    whole: results are kept whole until it is reached, the rest named by query.
    """
    tools = getattr(run.ctx, "tools", None)
    offered = list(getattr(tools, "probes", {}) or {})
    rank = {name: i for i, name in enumerate(offered)}
    excluded = _probe_names(run.param("probes", None))
    seen: set[str] = set()
    groups: dict[str, list[tuple[str, str]]] = {}
    left_out = failed = repeated = 0
    for r in run.record():
        name = str(getattr(r.probe, "name", "") or "")
        if name in excluded:
            left_out += 1
            continue
        if not getattr(r.result, "ok", True):
            failed += 1
            continue
        items = [json.dumps(e, default=str, ensure_ascii=False)
                 for e in (getattr(r.result, "evidence", None) or [])]
        body = "\n".join([str(r.result.summary or "").strip(), *items]).strip()
        if not body or body in seen:
            repeated += bool(body)
            continue
        seen.add(body)
        head = f"### [{r.id}] {_call(name, dict(r.arguments or {}))}"
        groups.setdefault(name, []).append((head, f"{head}\n{body}"))
    blocks = [b for name in sorted(groups, key=lambda n: rank.get(n, len(rank))) for b in groups[name]]
    shown, omitted, total = [], [], 0
    for head, block in blocks:
        if omitted or total + len(block) > EVIDENCE_CHARS:
            omitted.append(head.removeprefix("### "))
            continue
        shown.append(block)
        total += len(block) + 2
    text = "\n\n".join(shown) if shown else "(nothing was retrieved)"
    if omitted:
        text += (f"\n\n({len(omitted)} more results are not shown here; each can be run again as written: "
                 + "; ".join(omitted) + ")")
    return text, {"results": len(shown), "omitted": len(omitted), "chars": len(text),
                  "left_out": left_out, "failed": failed, "repeated": repeated}
