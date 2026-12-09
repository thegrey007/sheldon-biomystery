"""The method: plan, then rounds of Explore -> CandidateAnalysis ->
ComparativeAnalysis -> Exploit.

    round 1   explore opens the map and n hypotheses; all are tested locally
              (with `select_from_round: 1`, select picks `select_k` of them)
    round 2+  explore extends the map and proposes (or revives from the shelf);
              select picks at most `select_k` of the new, refined, repaired and
              revived; kept hypotheses carry over untested and take no slot
    each      candidate analysis per chosen hypothesis -> comparative analysis -> exploit
    end       budget, the round cap, or a round with nothing to test
    finalize  compose the answer from everything, whatever the budget says

`-p mode=staged` asks each stage on its own; `-p mode=session` runs a round's
deciding stages as turns of one conversation (`session.py`).
"""

from __future__ import annotations

import asyncio
import json
import re
from typing import Any

from sheldon.core.registry import methods
from sheldon.core.types import Prediction, RunContext, Task, Usage
from sheldon.methods.base import Method, answer_from_text, timer
from sheldon.methods.sheldon import analyses, candidate_analysis, measured_tests, resume, stages
from sheldon.methods.sheldon.run import Run, staged
from sheldon.methods.sheldon.state import PENDING


def _realize(run: Run, file_path: str) -> Any:
    if not file_path or not run.executable():
        return None
    try:
        path = file_path if file_path.startswith("/") or not run.workspace() else f"{run.workspace()}/{file_path}"
        program = open(path, encoding="utf-8").read()
        return run.ctx.benchmark.realize(run.task, {"program": program})
    except Exception as e:  # noqa: BLE001 - a broken artifact is an outcome, not a crash
        run.ctx.trace.log("realize.error", file_path=file_path, error=f"{type(e).__name__}: {e}")
        return None


async def finalize(run: Run) -> tuple[list[Any], Usage]:
    asked = await staged(run, stages.final_step(run))
    out = asked.parsed
    value = _realize(run, out.file_path.strip()) if out else None
    source = "artifact" if value is not None else "answer"
    leader = run.state.leader()
    if value is None and leader is not None:
        # The measured file, not a retyping of it: a program written into the
        # answer from memory scores below the file it was copying.
        value = _realize(run, leader.artifact)
        source = f"leader:{leader.id}" if value is not None else source
    if value is None:
        value = answer_from_text(run.ctx, run.task, out.answer if out else "")
    attempts = [value] if value is not None else []
    k = max(1, int(getattr(run.ctx.benchmark, "n_attempts", 1)))
    # The best artifacts on record back up a closing call that produced nothing usable.
    for h in run.state.ranked():
        if len(attempts) >= k:
            break
        extra = _realize(run, h.artifact)
        if extra is not None and all(extra != a for a in attempts):
            attempts.append(extra)
    run.ctx.trace.log("finalize", source=source, answer=str(value) if value is not None else None,
                      file_path=(out.file_path if out else ""), stopped_by=asked.stopped_by)
    return attempts[:k], asked.usage


def answer_key(text: str) -> frozenset[str]:
    """The answer as a set of lower-case word tokens, so that order and punctuation do not count.

    Two assignments of the same items to different groups or labels give the same set, and a changed
    explanation after the answer gives a different set."""
    return frozenset(re.findall(r"[a-z0-9_.\-]+", (text or "").lower()))


def answer_block_key(text: str) -> tuple[str, ...]:
    """The lower-case word tokens of the answer up to its first blank line, in order.

    Case, punctuation and spacing do not count; the explanation after the first blank line does not count;
    the order of the tokens counts, so an assignment that moves an item to another group is a change."""
    block = re.split(r"\n\s*\n", (text or "").strip(), maxsplit=1)[0]
    tokens = (t.strip(".-") for t in re.findall(r"[a-z0-9_.\-]+", block.lower()))
    return tuple(t for t in tokens if t)


SETTLE_KEYS = {"token_set": answer_key, "answer_block": answer_block_key}
#: The `settle_key` that asks the model, in one call with no tools, whether two interim answers are the same.
MODEL_CHECK = "model_check"


async def interim_answer(run: Run) -> tuple[str, Usage]:
    """The answer that finalize would give now, from one final-stage call; the state is not changed."""
    asked = await staged(run, stages.final_step(run))
    answer = asked.parsed.answer if asked.parsed else ""
    run.ctx.trace.log("settle.check", round=run.round, answer=answer, stopped_by=asked.stopped_by)
    return answer, asked.usage


async def same_answer(run: Run, earlier: str, later: str, settle_key: str) -> tuple[bool, Usage]:
    """Whether two consecutive interim answers count as the same answer for the settle stop.

    A key compares the two key values; an empty key is never the same. `model_check` makes one call; a blank
    answer or a reply that cannot be read counts as different, so that the check never stops a run on its own."""
    if settle_key != MODEL_CHECK:
        key = SETTLE_KEYS[settle_key]
        first = key(earlier)
        return bool(first) and first == key(later), Usage()
    if not earlier.strip() or not later.strip():
        run.ctx.trace.log("settle.same_answer", round=run.round, same=False, reason="blank answer", stopped_by=None)
        return False, Usage()
    asked = await staged(run, stages.same_answer_step(run, earlier, later))
    same = bool(asked.parsed and asked.parsed.same)
    reason = asked.parsed.reason if asked.parsed else ""
    run.ctx.trace.log("settle.same_answer", round=run.round, same=same, reason=reason[:600],
                      stopped_by=asked.stopped_by)
    return same, asked.usage


async def explore_regions(run: Run) -> Usage:
    """One call per picked hypothesis region, all at once, each blind to the other proposals. Returns the usage."""
    picks = stages.explore_region_picks(run)
    got = await asyncio.gather(*(staged(run, stages.explore_region_step(run, name)) for name in picks),
                               return_exceptions=True)
    usage = Usage()
    added, failed = [], []
    for name, asked in zip(picks, got):
        if isinstance(asked, Exception):
            failed.append(f"{name}: {type(asked).__name__}")
            added.append(None)
            continue
        usage += asked.usage
        added.append(stages.apply_explore_region(run, name, asked.parsed))
    if failed and len(failed) == len(picks):
        raise got[0]
    run.ctx.trace.log("explore_region.done", round=run.round, regions=picks, added=added, failed=failed)
    return usage


async def round_staged(run: Run) -> tuple[Usage, bool]:
    """One round with every stage asked on its own. Returns (usage, tested any)."""
    usage = Usage()
    # A full map is settled before explore proposes anything: one call with
    # the model's whole attention on which regions to fold, outside the
    # session's conversation in both modes, so the merge is one decision.
    for spaces in ([stages.merge_needed(run)] if stages.merge_needed(run) else []):
        asked = await staged(run, stages.merge_step(run, spaces))
        usage += asked.usage
        stages.apply_merge(run, asked.parsed, spaces)
    given = stages.given_explore(run)
    if given is not None:
        stages.apply_explore(run, given, [])
    else:
        asked = await staged(run, stages.explore_step(run))
        usage += asked.usage
        stages.apply_explore(run, asked.parsed, asked.retrievals)
    if stages.explore_independent(run):
        usage += await explore_regions(run)
    if stages.select_needed(run):
        asked = await staged(run, stages.select_step(run))
        usage += asked.usage
        chosen = stages.apply_select(run, asked.parsed)
    else:
        chosen = [h.id for h in run.state.of(PENDING)]
    chosen = chosen or stages.resumed_targets(run)
    if stages.blind_explore_on(run):
        asked = await staged(run, stages.explore_blind_step(run))
        usage += asked.usage
        chosen = list(dict.fromkeys(chosen + [h for h in [stages.apply_explore_blind(run, asked.parsed)] if h]))
    # `detail_variants`: the leading kept claim, with one detail changed in each variant, is tested beside
    # the round's own choice, so a claim that is near the answer can reach its exact form.
    leader = stages.variants_leader(run) if stages.detail_variants_count(run) and run.round >= 2 else None
    if leader is not None:
        asked = await staged(run, stages.detail_variants_step(run, leader))
        usage += asked.usage
        chosen = list(dict.fromkeys(chosen + stages.apply_detail_variants(run, asked.parsed, leader)))
    if not chosen:
        return usage, False
    usage += await candidate_analysis.run_all(run, chosen)
    # `measured_tests`: replace runs a measured test in place of the comparative analysis, and the comparative
    # analysis only when no test could be made; add runs the test after it.
    measured = stages.switch_text(run.param("measured_tests", "off"))
    if measured not in ("off", "replace", "add"):
        raise ValueError(f"sheldon: unknown measured_tests {measured!r}; use off, replace or add")
    filed = False
    if measured == "replace":
        u, filed = await measured_tests.run_test(run)
        usage += u
    if measured != "replace" or not filed:
        asked = await staged(run, stages.comparative_analysis_step(run))
        usage += asked.usage
        stages.apply_comparative_analysis(run, asked.parsed, asked.retrievals)
    if measured == "add":
        u, _filed = await measured_tests.run_test(run)
        usage += u
    # `denoise`: one control analysis per observation this round that supports or refutes a claim, before exploit.
    targets = stages.denoise_targets(run) if stages.denoise_mode(run) != "off" else []
    if targets:
        asked = await staged(run, stages.denoise_step(run, targets))
        usage += asked.usage
        stages.apply_denoise(run, asked.parsed, targets)
    asked = await staged(run, stages.exploit_step(run))
    usage += asked.usage
    if stages.shelve_check_on(run):
        # One call per proposed shelve, so each claim's refutes are read on their own.
        pairs = [(h, st) for h, st in ((h, stages.shelve_check_step(run, [h]))
                                       for h in stages.proposed_shelves(asked.parsed)) if st is not None]
        got = await asyncio.gather(*(staged(run, st) for _, st in pairs))
        parts = []
        for (h, _), g in zip(pairs, got):
            usage += g.usage
            parts.append(stages.claim_check(g.parsed, h))
        stages.apply_shelve_check(run, asked.parsed, stages.merged_checks(parts) if pairs else None)
    stages.apply_exploit(run, asked.parsed)
    return usage, True


#: The longest direct answer that a `direct_seed` hypothesis states in full.
DIRECT_SEED_MAX_CHARS = 2000


async def seed_from_direct(run: Run) -> Usage:
    """Run one plain direct attempt and file its answer as a pending round-1 hypothesis. Returns the usage."""
    from sheldon.methods.direct import Direct  # noqa: PLC0415

    got = await Direct().run(run.task, run.ctx)
    # A benchmark can parse the answer into a structure (an ARC grid is a list of rows); the hypothesis states it as text.
    raw = got.answer if isinstance(got.answer, str) else json.dumps(got.answer) if got.answer else ""
    answer = raw.strip()[:DIRECT_SEED_MAX_CHARS]
    h = run.state.add(f"The answer is: {answer}", "the answer of one plain single-agent attempt at the task",
                      "", 1) if answer else None
    run.ctx.trace.log("direct_seed", hypothesis=h.id if h else None, chars=len(answer))
    return got.usage


async def direct_first(run: Run) -> tuple[Prediction | None, Usage]:
    """Two plain direct runs, one after the other, and one check whether their answers are the same.
    Returns (the first run's prediction, usage) when they are the same, else (None, usage)."""
    from sheldon.methods.direct import Direct  # noqa: PLC0415

    usage = Usage()
    got = []
    for _ in range(2):
        p = await Direct().run(run.task, run.ctx)
        usage += p.usage
        got.append(p)
    texts = [g.answer if isinstance(g.answer, str) else json.dumps(g.answer) if g.answer else "" for g in got]
    same, u = await same_answer(run, texts[0], texts[1], MODEL_CHECK)
    usage += u
    run.ctx.trace.log("direct_first", same=same, chars=[len(t) for t in texts])
    return (got[0] if same else None), usage


@methods.register("sheldon")
class Sheldon(Method):
    name = "sheldon"
    blurb = "explore -> candidate analysis -> comparative analysis -> exploit, over hypothesis and observation spaces"
    version = "hd-8d"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        mode = str(self.param("mode", "staged"))
        if mode not in ("staged", "session"):
            raise ValueError(f"sheldon: unknown mode {mode!r}; use staged or session")
        if mode == "session" and stages.switch_text(self.param("measured_tests", "off")) != "off":
            raise ValueError("sheldon: measured_tests runs in staged mode only")
        if mode == "session" and self.param("resume_explore_statements", None):
            raise ValueError("sheldon: resume_explore_statements runs in staged mode only")
        run = Run(ctx=ctx, task=task, param=self.param)
        usage = Usage()
        stop = "max_rounds"
        fallback: Prediction | None = None
        with timer() as t:
            # A resumed run opens on another run's belief state, so it must not
            # re-plan or re-measure the seed: both are already in the state it
            # just restored, and measuring the seed again spends an objective
            # call to learn a number it has.
            done = resume.apply(run)
            # An interrupted task opens after its newest checkpointed round (`round_<N>.json`).
            restarted, saved = resume.apply_checkpoint(run) if not done else (0, None)
            loop_saved = (saved or {}).get("loop") or {}
            if saved:
                usage += Usage(**saved.get("usage") or {})
            stages.configure_options(run)
            # `direct_first_agree`: two plain direct runs first; when they give the same answer it is the run's
            # answer and no round opens.
            if not done and not restarted and self.param("direct_first_agree", False):
                fallback, u = await direct_first(run)
                usage += u
                if fallback is not None:
                    stop = "direct_agree"
            if not done and not restarted and fallback is None:
                usage += await stages.plan(run)
                await candidate_analysis.measure_seed(run)
                # `direct_seed`: one plain direct run before round 1; its answer joins the state as a pending
                # hypothesis, so round 1 tests a reading that the staged explore may never state.
                if self.param("direct_seed", False):
                    usage += await seed_from_direct(run)
                # `analyses_seed`: independent analyses before round 1; their distinct leading answers and
                # rivals join the state as pending hypotheses, and round 1's explore proposes other kinds.
                if self.param("analyses_seed", False):
                    usage += await analyses.seed(run)
            cap = 0 if fallback is not None else ctx.budget.max_rounds or int(self.param("rounds", 6))
            round_costs: list[float] = list(loop_saved.get("round_costs") or [])
            interim: list[str] = list(loop_saved.get("interim") or [])
            # One entry per interim answer after the first: whether it is the same as the one before.
            unchanged: list[bool] = list(loop_saved.get("unchanged") or [])
            if restarted:
                # the rounds left of this task's own cap, counted from its first round
                cap = max(0, cap - restarted)
                done = restarted
            settle_key = str(self.param("settle_key", "token_set"))
            if settle_key != MODEL_CHECK and settle_key not in SETTLE_KEYS:
                raise ValueError(f"sheldon: unknown settle_key {settle_key!r}; use "
                                 f"{', '.join([*SETTLE_KEYS, MODEL_CHECK])}")
            for round_i in range(done + 1, done + cap + 1):
                why = ctx.budget.reason()
                if why is not None:
                    stop = f"budget:{why.split(':')[0]}"
                    break
                # A spent objective budget leaves
                # a round nothing to measure; opening one pays for refusals.
                exhausted = getattr(ctx.benchmark, "objective_exhausted", None)
                if exhausted is not None and exhausted(task):
                    stop = "objective_exhausted"
                    break
                # A round is not opened that the money left cannot mostly pay
                # for: every loop in such a round is cut off, and an engine
                # costed after the fact takes the run past its cap.
                left = ctx.budget.usd_left()
                if round_costs and left is not None:
                    per_round = sum(round_costs) / len(round_costs)
                    if left < float(self.param("round_reserve", 0.5)) * per_round:
                        stop = "budget:round_reserve"
                        ctx.trace.log("budget.stop", where="round", usd_left=left, usd_per_round=per_round)
                        break
                opened_at = ctx.budget.spent.cost_usd
                ctx.budget.start_round()
                run.round = round_i
                if mode == "session":
                    from sheldon.methods.sheldon import session  # noqa: PLC0415

                    u, tested = await session.round_session(run)
                else:
                    u, tested = await round_staged(run)
                usage += u
                round_costs.append(ctx.budget.spent.cost_usd - opened_at)
                run.state.close_round()
                ctx.trace.log("round.done", round=round_i, best=run.state.best(),
                              tested=[h.id for h in run.state.of("tested")],
                              shelved=[h.id for h in run.state.of("shelved")],
                              observations=len(run.state.observations))
                if not tested:
                    stop = "nothing_to_test"
                    break
                # `fallback_direct_on_empty_round1`: when round 1's exploit keeps and refines nothing, the
                # rest of the run goes to one plain direct run, which answers for the task.
                if (self.param("fallback_direct_on_empty_round1", False) and round_i == 1
                        and not (run.exploit_decisions.get("keep") or run.exploit_decisions.get("refine"))):
                    from sheldon.methods.direct import Direct  # noqa: PLC0415

                    ctx.trace.log("fallback.direct", round=round_i)
                    fallback = await Direct().run(task, ctx)
                    usage += fallback.usage
                    stop = "fallback_direct"
                    break
                if not ctx.budget.ok():
                    stop = f"budget:{ctx.budget.spend_reason()}"
                    break
                # `round_check`: a proof check of the round's interim answer; what it finds is filed
                # as observations, so the next round and the settle test see it.
                if self.param("round_check", False):
                    answer, u = await interim_answer(run)
                    usage += u
                    asked = await staged(run, stages.round_check_step(run, answer))
                    usage += asked.usage
                    stages.apply_round_check(run, asked.parsed, asked.retrievals)
                    if not ctx.budget.ok():
                        stop = f"budget:{ctx.budget.spend_reason()}"
                        break
                # `settle_rounds` n > 0: stop once the interim answer has been the same
                # after n + 1 consecutive rounds; `settle_key` (token_set, answer_block or
                # model_check) says what "the same" compares.
                settle = int(self.param("settle_rounds", 0))
                if settle > 0:
                    answer, u = await interim_answer(run)
                    usage += u
                    if interim:
                        same, u = await same_answer(run, interim[-1], answer, settle_key)
                        usage += u
                        unchanged.append(same)
                    interim.append(answer)
                    if len(unchanged) >= settle and all(unchanged[-settle:]):
                        # `settle_ends_run` false: every check runs and is logged, but the run goes on
                        # to the round cap, so each stop rule can be read from the same run.
                        if bool(self.param("settle_ends_run", True)):
                            stop = "settled"
                            break
                        ctx.trace.log("settle.would_stop", round=round_i)
                resume.write_checkpoint(run, usage, {"round_costs": round_costs, "interim": interim,
                                                     "unchanged": unchanged})
            if fallback is not None:
                attempts = list(fallback.attempts or ([fallback.answer] if fallback.answer else []))
            elif stop == "settled" and bool(self.param("settled_keeps_interim", False)) and \
                    interim[-1].strip() and (kept := answer_from_text(ctx, task, interim[-1])) is not None:
                # The settle check just compared this answer; a new final call would sample it again.
                attempts = [kept]
                ctx.trace.log("finalize", source="interim", answer=str(kept), file_path="", stopped_by=None)
            else:
                # `check_before_finalize`: one analysis compares the candidates; finalize reads its report.
                if self.param("check_before_finalize", False):
                    usage += await analyses.check(run)
                attempts, u = await finalize(run)
                usage += u
        snapshot = {"round": run.round, "stop_reason": stop, **run.state.snapshot()}
        ctx.trace.log("sheldon.final", **snapshot)
        return Prediction(
            task_id=task.id, answer=attempts[0] if attempts else None, attempts=attempts,
            belief=snapshot, rounds=run.round, usage=usage, wall_s=t.elapsed,
            extra={"stop_reason": stop},
        )
