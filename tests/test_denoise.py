"""`denoise: true`: observations are checked, blind to the hypotheses, before
they count; robust findings are judged against every live hypothesis."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from sheldon import smoke
from sheldon.core.budget import Budget
from sheldon.core.probes import ProbeResult, Retrieval
from sheldon.methods.sheldon import denoise
from sheldon.methods.sheldon.denoise import DenoiseFinding, DenoiseOut, JudgeOut, JudgeVerdict
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.state import State
from tests.test_handin_flow import FlowRun


def _run(**params):
    run = FlowRun(lambda p, t: None, {"denoise": True, **params})
    denoise.configure(run)
    return run


def _obs(run, content, verdicts, round_i=1):
    return run.state.observe(content, "", ["r1"], round_i, "local",
                             [{"hypothesis": h, "relation": r, "why": "w"} for h, r in verdicts])


def _ret(rid, text):
    return Retrieval(rid, SimpleNamespace(name="run_shell"), {}, ProbeResult(summary=text))


# ---- tracing numbers to the check's own output ----

def test_a_statement_is_traced_when_one_of_its_numbers_was_printed():
    assert denoise.traced("2,092 items show the pattern", "count: 2092\n")
    assert denoise.traced("drops 2.3-fold (43 to 18)", "a 43\nb 18\n")  # arithmetic on printed numbers
    assert not denoise.traced("enrichment FDR 1e-45 over 287 items", "nothing like that here")
    assert denoise.traced("the pattern singles nothing out", "")  # no number, nothing to trace
    assert not denoise.traced("12 items", "item 120\n")  # whole numbers only


# ---- state: only robust findings count ----

def test_only_robust_findings_count_and_every_tier_is_labelled():
    run = _run()
    s = run.state
    h1 = s.add("claim one", "why", "r", 1)
    a = _obs(run, "x is zero in both", [(h1.id, "supports")])
    b = _obs(run, "y drops 2.3x", [(h1.id, "refutes")])
    assert s.counts(h1.id) == (0, 0)  # nothing checked yet
    a.tier, a.denoised = "artifact", "the zero pattern occurs in 2092 items"
    b.tier, b.denoised, b.limits = "robust", "y drops 2.3x in both", "why y drops"
    assert s.counts(h1.id) == (0, 1)
    text = s.render_observation(a)
    assert "artifact" in text and "does not count" in text and "2092 items" in text
    ev = s.render_evidence([h1.id])
    assert "y drops 2.3x in both" in ev and "not counted (not robust): " + a.id in ev


def test_off_nothing_changes():
    s = State()
    h = s.add("claim", "why", "r", 1)
    s.observe("x", "", [], 1, "local", [{"hypothesis": h.id, "relation": "supports", "why": ""}])
    assert s.counts(h.id) == (1, 0) and "checked:" not in s.render_observations()


def test_denoise_refuses_attached_observations():
    run = FlowRun(lambda p, t: None, {"denoise": True})
    run.state.attached = True
    with pytest.raises(ValueError, match="attached"):
        denoise.configure(run)


# ---- what gets checked, and how the check is filed ----

def test_pending_takes_unchecked_decisive_findings_most_relied_on_first():
    run = _run(denoise_max_findings=2)
    h1, h2 = run.state.add("one", "w", "r", 1), run.state.add("two", "w", "r", 1)
    lone = _obs(run, "a", [(h1.id, "supports")])
    both = _obs(run, "b", [(h1.id, "supports"), (h2.id, "refutes")])
    _obs(run, "c", [(h1.id, "neutral")])  # relied on by nothing
    done = _obs(run, "d", [(h2.id, "supports")])
    done.tier = "robust"
    assert [o.id for o in denoise.pending(run)] == [both.id, lone.id]


def test_the_check_is_blind_to_the_hypotheses():
    run = _run()
    h = run.state.add("the secret leading claim", "w", "r", 1)
    o = _obs(run, "x is zero in both", [(h.id, "supports")])
    step = denoise.check_step(run, [o])
    prompt = render(step.template, **step.context)
    assert "x is zero in both" in prompt.user and "secret leading claim" not in prompt.user
    assert h.id not in prompt.user


def test_untraced_or_uncommanded_statements_are_unconfirmed():
    run = _run()
    h = run.state.add("one", "w", "r", 1)
    a, b, c = (_obs(run, t, [(h.id, "supports")]) for t in ("a", "b", "c"))
    out = DenoiseOut(findings=[
        DenoiseFinding(observation=a.id, tier="robust", statement="2092 items show it"),
        DenoiseFinding(observation=b.id, tier="robust", statement="FDR 1e-45 over 287 items"),
        DenoiseFinding(observation=c.id, tier="artifact", statement="occurs at chance, 2092 items"),
    ])
    tiers = denoise.apply_check(run, out, [_ret("r9", "2092\n")])
    assert tiers == {a.id: "robust", b.id: "unconfirmed", c.id: "artifact"}
    assert a.checked_by == ["r9"]
    assert denoise.apply_check(run, DenoiseOut(findings=[DenoiseFinding(
        observation=a.id, tier="robust", statement="holds")]), []) == {a.id: "unconfirmed"}


# ---- the tier rates the check's own statement ----

def _fragile(obs_id, check=""):
    return DenoiseOut(findings=[DenoiseFinding(observation=obs_id, tier="fragile", statement="holds",
                                               weak_point={"check": check, "result": "r"})])


def test_a_mismatch_with_the_report_alone_is_sent_back_once_then_kept():
    run = _run()
    h = run.state.add("one", "w", "r", 1)
    o = _obs(run, "a", [(h.id, "supports")])
    need = denoise.check_step(run, [o]).require
    out = _fragile(o.id, "re-derive")
    msg = need(out)
    assert msg and f"[{o.id}]" in msg and "Numbers that differ from the ones first reported do not count" in msg
    assert need(out) is None  # the second identical hand-in is accepted
    denoise.apply_check(run, out, [_ret("r9", "x\n")])
    assert o.tier == "fragile"
    done = [e for k, e in run.events if k == "denoise.done"][-1]
    assert done["weak_point_missing"] == [o.id]


def test_a_named_weak_point_passes():
    run = _run()
    h = run.state.add("one", "w", "r", 1)
    o = _obs(run, "a", [(h.id, "supports")])
    need = denoise.check_step(run, [o]).require
    assert need(_fragile(o.id, "analysis choices")) is None
    assert need(_fragile(o.id, "Independent confirmation: replicate 2")) is None
    assert DenoiseFinding.model_validate({"weak_point": "detection floor: 0.1 vs 0.08"}).weak_point.check


def test_a_corrected_statement_that_held_is_robust_and_the_mismatch_is_kept():
    run = _run()
    h = run.state.add("one", "w", "r", 1)
    o = _obs(run, "804 up and 651 down vs 50/54 null", [(h.id, "supports")])
    out = DenoiseOut(findings=[DenoiseFinding(
        observation=o.id, tier="robust", matches_original="partly",
        statement="239 up and 172 down vs null 5/4; the reported 804/651 are not reproduced")])
    assert denoise.check_step(run, [o]).require(out) is None
    assert denoise.apply_check(run, out, [_ret("r9", "up 239 down 172\nnull 5 4\n")]) == {o.id: "robust"}
    assert o.matches_original == "partly" and o.weak_point == {}
    lines = "\n".join(run.state._tier_lines(o))
    assert "matches the original report: partly" in lines and "held in every check it ran" in lines
    o.tier = "fragile"
    assert "a check pulled against it" in "\n".join(run.state._tier_lines(o))


def test_the_check_prompt_says_the_tier_rates_the_statement():
    run = _run()
    h = run.state.add("the secret leading claim", "w", "r", 1)
    o = _obs(run, "x", [(h.id, "supports")])
    step = denoise.check_step(run, [o])
    text = render(step.template, **step.context).user
    assert "`tier` rates your `statement`, not the observation as it was first reported" in text
    for line in ("**robust**: your statement held", "**fragile**: a check you ran pulled",
                 "**artifact**: the pattern occurs", "**unconfirmed**: no version"):
        assert line in text
    assert "`matches_original`" in text and "`weak_point`" in text
    assert "secret leading claim" not in text


# ---- the judge ----

def test_a_hypothesis_born_later_is_judged_against_earlier_robust_findings():
    run = _run()
    s = run.state
    h1 = s.add("one", "w", "r", 1)
    o = _obs(run, "y drops", [(h1.id, "supports")])
    o.tier, o.denoised = "robust", "y drops 2.3x"
    found, live = denoise.judge_pairs(run)
    denoise.apply_judge(run, JudgeOut(verdicts=[JudgeVerdict(finding=o.id, hypothesis=h1.id, relation="neutral")]),
                        found, live)
    assert o.verdicts[h1.id]["relation"] == "neutral" and o.raw_verdicts[h1.id]["relation"] == "supports"
    assert denoise.judge_pairs(run)[0] == []  # nothing left to judge
    h2 = s.add("two, proposed in round 2", "w", "r", 2)
    found, live = denoise.judge_pairs(run)
    assert [x.id for x in found] == [o.id] and h2 in live
    denoise.apply_judge(run, JudgeOut(verdicts=[JudgeVerdict(finding=o.id, hypothesis=h2.id, relation="supports")]),
                        found, live)
    assert s.counts(h2.id) == (1, 0)


def test_other_stages_are_told_what_the_tiers_mean_only_when_on():
    from sheldon.methods.stage import Prompt

    on, off = _run(), FlowRun(lambda p, t: None, {})
    denoise.configure(off)
    p = Prompt(system="", user="base")
    assert "Only observations marked robust count" in denoise.extend(on, "finalize", p).user
    assert denoise.extend(off, "finalize", p).user == "base"
    assert denoise.extend(on, "denoise", p).user == "base"


# ---- one pass on the scripted model, end to end ----

async def test_a_pass_checks_with_commands_then_judges():
    def responder(prompt, tools):
        names = {t["name"] for t in tools}
        if "submit_denoise" in names:
            if "count 2092" not in prompt:
                return {"name": "run_shell", "input": {"argument": "count"}}
            return {"name": "submit_denoise", "input": {"findings": [
                {"observation": "o1", "tier": "artifact", "statement": "2092 items show the same pattern",
                 "not_established": "which item is the answer"},
                {"observation": "o2", "tier": "robust", "statement": "y drops in 2092 of 2092 reads",
                 "checks": [{"check": "base rate", "result": "only y"}]}]}}
        return None

    run = FlowRun(responder, {"denoise": True}, Budget(max_usd=None, max_calls=None))

    async def shell(argument=""):
        return ProbeResult(summary="count 2092")

    run.ctx.tools.probes["run_shell"].fn = shell
    denoise.configure(run)
    h1 = run.state.add("x is the answer", "w", "r", 1)
    _obs(run, "x is zero in both", [(h1.id, "supports")])
    _obs(run, "y drops", [(h1.id, "refutes")])
    run.ctx.llm.responder = lambda prompt, schema: (
        {"verdicts": [{"finding": "o2", "hypothesis": h1.id, "relation": "refutes", "why": "y, not x"}]}
        if schema is JudgeOut else None)
    await denoise.run_pass(run)
    s = run.state
    assert (s.observations["o1"].tier, s.observations["o2"].tier) == ("artifact", "robust")
    assert s.counts(h1.id) == (0, 1)
    kinds = [k for k, _ in run.events]
    assert "denoise.done" in kinds and "denoise.judged" in kinds


# ---- the whole loop still runs with the switch on ----

@pytest.mark.parametrize("mode", ["staged", "session"])
async def test_the_loop_runs_with_denoise_on(mode):
    seen = []
    summary = await smoke.run(mode, params={"denoise": True},
                              inspect=lambda runs: seen.extend(p.read_text() for p in runs.glob("*/traces/*.jsonl")))
    assert summary["errors"] == 0 and summary["n"] == 3
    text = "".join(seen)
    assert '"denoise.on"' in text and '"denoise.pass"' in text


# ---- built from: explained, not supported ----

def _robust(o, text="holds"):
    o.tier, o.denoised = "robust", text
    return o


def test_findings_a_hypothesis_was_built_from_are_explained_not_support():
    run = _run()
    s = run.state
    h1 = s.add("first", "w", "r", 1)
    o1 = _robust(_obs(run, "a", [(h1.id, "neutral")]))
    o2 = _robust(_obs(run, "b", [(h1.id, "neutral")]))
    h2 = s.add("built on o1", "w", "r", 2)
    assert denoise.link(run, h2, [{"observation": "o1", "how": "a rises"}, {"observation": "o99"},
                                  {"observation": "[O1]"}]) == ["o1"]
    o1.verdicts[h2.id] = {"relation": "supports", "why": ""}
    o2.verdicts[h2.id] = {"relation": "supports", "why": ""}  # old, but not named: counts
    assert s.counts(h2.id) == (1, 0) and [o.id for o in s.explained(h2.id)] == ["o1"]
    o1.verdicts[h2.id] = {"relation": "refutes", "why": ""}
    assert s.counts(h2.id) == (1, 1) and s.explained(h2.id) == []


def test_a_hypothesis_built_from_everything_can_still_earn_support():
    run = _run()
    s = run.state
    h1 = s.add("first", "w", "r", 1)
    for t in ("a", "b"):
        _robust(_obs(run, t, [(h1.id, "supports")]))
    h2 = s.add("built on all", "w", "r", 2)
    denoise.link(run, h2, [{"observation": o, "how": ""} for o in s.observations])
    for o in s.observations.values():
        o.verdicts[h2.id] = {"relation": "supports", "why": ""}
    assert s.counts(h2.id) == (0, 0) and len(s.explained(h2.id)) == 2
    _robust(_obs(run, "c, the test of its prediction", [(h2.id, "supports")], round_i=2))
    assert s.counts(h2.id) == (1, 0)


def test_explained_breaks_ties_and_a_refinement_keeps_its_parents_basis():
    run = _run()
    s = run.state
    h1, h2 = s.add("one", "w", "r", 1), s.add("two", "w", "r", 1)
    o = _robust(_obs(run, "a", [(h1.id, "supports"), (h2.id, "supports")]))
    denoise.link(run, h1, [{"observation": o.id, "how": "a"}])
    denoise.link(run, h2, [{"observation": o.id, "how": "a"}])
    h3 = s.add("three", "w", "r", 1)
    for h in (h1, h2, h3):
        s.tested(h, 1)
    o.verdicts[h3.id] = {"relation": "neutral", "why": ""}
    assert [h.id for h in s.ranked()][:2] in ([h1.id, h2.id], [h2.id, h1.id]) and s.ranked()[-1] is h3
    child = s.refine(h1, "one, sharper", "w", 2)
    o2 = _robust(_obs(run, "b", [(h1.id, "neutral")]))
    denoise.link(run, child, [{"observation": o2.id, "how": "b"}])
    assert [b["observation"] for b in child.built_from] == [o.id, o2.id]


def test_built_from_is_added_to_claims_only_when_on():
    from sheldon.methods.sheldon import predictions
    from sheldon.methods.sheldon.schemas import ExploreOut, ReviseOut

    on, off = _run(), FlowRun(lambda p, t: None, {})
    denoise.configure(off)
    a = denoise.augment(ExploreOut)
    assert a is denoise.augment(ExploreOut)
    assert "built_from" in a.model_fields["hypotheses"].annotation.__args__[0].model_fields
    assert "built_from" in denoise.augment(ReviseOut).model_fields["ops"].annotation.__args__[0].model_fields
    step = denoise.check_step(on, [])
    assert denoise.adapt(off, step) is step
    both = denoise.augment(predictions.augment(ExploreOut))
    item = both.model_fields["hypotheses"].annotation.__args__[0].model_fields
    assert "built_from" in item and "predictions" in item
    assert off.state.add("x", "w", "r", 1).built_from == []
    assert denoise.link(off, off.state.hypotheses["h1"], [{"observation": "o1"}]) == []


def test_the_stages_see_what_was_explained():
    from sheldon.methods.stage import Prompt

    run = _run()
    s = run.state
    h1 = s.add("first", "w", "r", 1)
    o = _robust(_obs(run, "a", [(h1.id, "supports")]))
    denoise.link(run, h1, [{"observation": o.id, "how": "a rises in both"}])
    text = s.render_evidence([h1.id])
    assert "explained, built from (not counted as support): o1 (a rises in both)" in text
    assert "supports [o1]" not in text
    p = Prompt(system="", user="base")
    assert "list them in `built_from`" in denoise.extend(run, "explore", p).user
    assert "it also keeps its parent's" in denoise.extend(run, "exploit", p).user
    assert "has explained them but has not been supported" in denoise.extend(run, "finalize", p).user


async def test_the_loop_runs_with_denoise_and_predictions_on():
    summary = await smoke.run("session", params={"denoise": True, "predictions": True})
    assert summary["errors"] == 0 and summary["n"] == 3


# ---- a claim refuted in part is narrowed or split, not shelved whole ----

def test_exploit_and_the_judge_are_told_to_keep_the_part_that_stands():
    from sheldon.methods.stage import Prompt

    run = _run()
    text = denoise.extend(run, "exploit", Prompt(system="", user="")).user
    assert "keep the part that stands" in text and "the part it refutes, not a condition" in text
    h = run.state.add("one", "w", "r", 1)
    o = _robust(_obs(run, "a", [(h.id, "supports")]))
    step = denoise.judge_step(run, [o], [h])
    assert "which part it refutes and which part still stands" in render(step.template, **step.context).user


def test_a_split_under_denoise_keeps_the_basis_and_sets_aside_the_refuted_part():
    from sheldon.methods.sheldon.schemas import PartDraft, ReviseOpSplit, ReviseOutSplit
    from sheldon.methods.sheldon.stages import apply_exploit

    run = _run(exploit_split=True)
    s = run.state
    h = s.add("x rises in every part", "w", "r", 1)
    o = _robust(_obs(run, "x rises in parts A and B, falls in C", [(h.id, "refutes")]))
    denoise.link(run, h, [{"observation": o.id, "how": "x rises"}])
    s.tested(h, 1)
    out = ReviseOutSplit(ops=[ReviseOpSplit(hypothesis=h.id, op="split", rationale="o1", parts=[
        PartDraft(statement="x rises in parts A and B", why="o1"),
        PartDraft(statement="x rises in part C", refuted=True, why="o1: C falls")])])
    apply_exploit(run, out)
    kids = [c for c in s.hypotheses.values() if c.parent == h.id]
    assert len(kids) == 2
    stands = next(c for c in kids if "A and B" in c.statement)
    refuted = next(c for c in kids if "part C" in c.statement)
    assert stands.status != "shelved" and refuted.status == "shelved" and "C falls" in refuted.reason
    assert [b["observation"] for b in stands.built_from] == [o.id]


def test_the_fixed_arm_config_switches_on_all_three():
    from pathlib import Path

    from sheldon.core.config import Config

    path = Path(__file__).resolve().parents[1] / "configs/biomysterybench/42_denoise_fixed.yaml"
    cfg = Config.load(path)
    assert {k: cfg.params.get(k) for k in ("denoise", "predictions", "exploit_split")} == \
        {"denoise": True, "predictions": True, "exploit_split": True}
    assert cfg.tasks == "recx4bsaa5zoxy3nv,hb028" and cfg.tag == "bmb-e-denoise-fixed"


async def test_the_loop_runs_with_denoise_predictions_and_split_on():
    summary = await smoke.run("session", params={"denoise": True, "predictions": True, "exploit_split": True})
    assert summary["errors"] == 0 and summary["n"] == 3
