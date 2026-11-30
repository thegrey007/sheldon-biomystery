"""`reject: true`: a claim the robust findings refute is rejected, not parked,
and the closing call reads live, untested, shelved and rejected apart."""

from __future__ import annotations

import pytest

from sheldon import smoke
from sheldon.methods.sheldon import denoise, reject
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import (
    FinalOut,
    PartDraft,
    ReviseOp,
    ReviseOpSplit,
    ReviseOut,
    ReviseOutSplit,
)
from sheldon.methods.sheldon.stages import apply_exploit, final_step
from sheldon.methods.stage import Prompt
from tests.test_handin_flow import FlowRun


def _run(**params):
    run = FlowRun(lambda p, t: None, {"denoise": True, "reject": True, **params})
    denoise.configure(run)
    reject.configure(run)
    return run


def _obs(run, content, tier="robust", verdicts=()):
    o = run.state.observe(content, "", ["r1"], 1, "local",
                          [{"hypothesis": h, "relation": r, "why": "w"} for h, r in verdicts])
    o.tier, o.denoised = tier, content
    return o


def _tested(run, statement):
    h = run.state.add(statement, "w", "r", 1)
    run.state.tested(h, 1)
    return h


def _final_text(run):
    step = final_step(run)
    return render(step.template, **step.context).user


# ---- off: nothing changes ----

def test_off_the_schema_prompts_and_final_list_are_unchanged():
    on, off = _run(), FlowRun(lambda p, t: None, {"denoise": True})
    denoise.configure(off)
    reject.configure(off)
    assert reject.adapt(off, final_step(off)).schema is FinalOut
    p = Prompt(system="s", user="u")
    for tag in ("explore", "exploit", "finalize"):
        assert reject.extend(off, tag, p) == p
        assert reject.extend(on, tag, p) != p
    for run in (on, off):
        h = _tested(run, "claim one")
        run.state.shelve(h, "no robust finding yet", 1)
    assert "_Live hypotheses, best first_" not in _final_text(off)
    assert "_Live hypotheses, best first_" in _final_text(on)


def test_reject_needs_denoise_and_refuses_attached_and_evidence_finalize():
    with pytest.raises(ValueError, match="denoise"):
        reject.configure(FlowRun(lambda p, t: None, {"reject": True}))
    run = FlowRun(lambda p, t: None, {"reject": True, "denoise": True})
    run.state.attached = True
    with pytest.raises(ValueError, match="attached"):
        reject.configure(run)
    with pytest.raises(ValueError, match="finalize: evidence"):
        reject.configure(FlowRun(lambda p, t: None, {"reject": True, "denoise": True, "finalize": "evidence"}))


def test_the_revise_schema_offers_reject_only_when_on():
    plain = reject.augment(ReviseOut).model_fields["ops"].annotation.__args__[0]
    assert "reject" in plain.model_fields["op"].annotation.__args__ and "refuted_by" in plain.model_fields
    split = reject.augment(ReviseOutSplit).model_fields["ops"].annotation.__args__[0]
    assert {"split", "reject"} <= set(split.model_fields["op"].annotation.__args__)
    assert reject.augment(FinalOut) is FinalOut


# ---- where a claim gets rejected ----

def test_reject_with_a_robust_finding_marks_the_claim_rejected():
    run = _run()
    h = _tested(run, "gene X is the target")
    o = _obs(run, "gene X total unchanged")
    op = reject.augment(ReviseOut)(ops=[{"hypothesis": h.id, "op": "reject", "refuted_by": [o.id, "o99"],
                                         "rationale": f"{o.id}: total unchanged"}])
    done = apply_exploit(run, op)
    assert h.status == "shelved" and h.rejected == [o.id] and done["reject"] == [h.id]
    assert ("exploit.reject", {"round": 1, "hypothesis": h.id, "refuted_by": [o.id]}) in run.events
    assert f"rejected (round 1) by {o.id}" in run.state.render_hypothesis(h)


def test_reject_citing_no_robust_finding_is_a_plain_shelve():
    run = _run()
    h = _tested(run, "gene X is the target")
    o = _obs(run, "gene X looks odd", tier="fragile")
    op = reject.augment(ReviseOut)(ops=[{"hypothesis": h.id, "op": "reject", "refuted_by": [o.id],
                                         "rationale": "looks odd"}])
    done = apply_exploit(run, op)
    assert h.status == "shelved" and h.rejected == [] and done["shelve"] == [h.id]
    assert "reject.unsupported" in [k for k, _ in run.events]


def test_a_refuted_part_of_a_split_that_cites_a_robust_finding_is_rejected():
    run = _run(exploit_split=True)
    h = _tested(run, "x rises in every part")
    o = _obs(run, "x falls in part C")
    out = ReviseOutSplit(ops=[ReviseOpSplit(hypothesis=h.id, op="split", parts=[
        PartDraft(statement="x rises in parts A and B", why="no finding against"),
        PartDraft(statement="x rises in part C", refuted=True, why=f"{o.id}: C falls")])])
    apply_exploit(run, out)
    kids = {c.statement: c for c in run.state.children(h.id)}
    assert kids["x rises in part C"].rejected == [o.id]
    assert kids["x rises in parts A and B"].status != "shelved"
    assert not run.state.closed(h.id)  # one part still stands


def test_off_a_refuted_part_is_shelved_as_before():
    run = FlowRun(lambda p, t: None, {"denoise": True, "exploit_split": True})
    denoise.configure(run)
    h = _tested(run, "x rises in every part")
    o = _obs(run, "x falls in part C")
    apply_exploit(run, ReviseOutSplit(ops=[ReviseOpSplit(hypothesis=h.id, op="split", parts=[
        PartDraft(statement="A and B", why="-"), PartDraft(statement="C", refuted=True, why=o.id)])]))
    assert all(not c.rejected for c in run.state.children(h.id))


# ---- closed lines of claims, revive, and the closing call ----

def _recx4_like(run):
    """h1 refined into h10, h10 split into h16 and h17, both refuted; h7 live; h21 pending."""
    s = run.state
    o24, o37 = _obs(run, "gene total unchanged"), _obs(run, "no other isoform halves")
    h1 = _tested(run, "SRSF1 is the target")
    h7 = _tested(run, "the SRSF1-201 drop is technical dropout")
    h10 = s.refine(h1, "SRSF1-201 loss is the knockdown", "w", 2)
    s.shelve(h1, f"refined into {h10.id}", 2)
    s.tested(h10, 2)
    h16, h17 = s.refine(h10, "gene-level knockdown", "w", 3), s.refine(h10, "isoform knockdown", "w", 3)
    s.shelve(h10, f"split into {h16.id}, {h17.id}", 3)
    s.reject(h16, [o24.id], "the gene-level claim fails", 3)
    s.reject(h17, [o37.id, o24.id], "the knockdown reading is refuted", 4)
    h21 = s.add("SF3B1 is the target", "w", "r", 4)
    parked = _tested(run, "ADD3 is the target")
    s.shelve(parked, "no robust finding yet", 2)
    return dict(h1=h1, h7=h7, h10=h10, h16=h16, h17=h17, h21=h21, parked=parked, o24=o24, o37=o37)


def test_a_line_of_claims_is_closed_when_every_refinement_was_rejected():
    run = _run()
    h = _recx4_like(run)
    s = run.state
    assert all(s.closed(h[k].id) for k in ("h1", "h10", "h16", "h17"))
    assert not s.closed(h["parked"].id) and not s.closed(h["h7"].id)
    story = s.shelf_story(h["h1"].id)
    assert "the gene-level claim fails" in story and "the knockdown reading is refuted" in story


def test_closed_claims_are_never_offered_to_revive():
    run = _run()
    h = _recx4_like(run)
    ids = {x.id for x in run.state.eligible(10, 3, stagnating=True)}
    assert h["parked"].id in ids and not ids & {h[k].id for k in ("h1", "h10", "h16", "h17")}


def test_the_closing_call_reads_four_groups():
    run = _run()
    h = _recx4_like(run)
    text = _final_text(run)
    heads = ["_Live hypotheses, best first_", "_Not yet tested_", "_Shelved, with why_", "_Rejected_"]
    at = [text.index(x) for x in heads]
    assert at == sorted(at)
    live, untested, shelved, rejected = (text[a:b] for a, b in zip(at, at[1:] + [len(text)], strict=True))
    assert f"[{h['h7'].id}]" in live and f"[{h['h1'].id}]" not in live
    assert f"[{h['h21'].id}]" in untested
    assert f"[{h['parked'].id}]" in shelved
    assert all(f"[{h[k].id}]" in rejected for k in ("h1", "h10", "h16", "h17"))
    assert "the gene-level claim fails" in rejected  # h1's story, two steps down
    assert "Do not answer from a rejected hypothesis" in reject.extend(run, "finalize", Prompt("", "")).user


def test_the_wording_is_as_approved():
    run = _run()
    ex = reject.extend(run, "exploit", Prompt("", "")).user
    assert "Use `reject` for a claim that robust findings refute" in ex
    assert "reject only that part" in ex and "has to earn its support again" in ex
    assert reject.extend(run, "explore", Prompt("", "")).user.strip() == "Rejected hypotheses cannot be revived."


# ---- config and the whole loop ----

def test_the_reject_config():
    from pathlib import Path

    from sheldon.core.config import Config

    cfg = Config.load(Path(__file__).resolve().parents[1] / "configs/biomysterybench/43_reject.yaml")
    assert {k: cfg.params.get(k) for k in ("denoise", "predictions", "exploit_split", "reject")} == \
        {"denoise": True, "predictions": True, "exploit_split": True, "reject": True}
    assert cfg.tasks == "recx4bsaa5zoxy3nv" and cfg.tag == "bmb-e-reject"


@pytest.mark.parametrize("mode", ["staged", "session"])
async def test_the_loop_runs_with_every_switch_on(mode):
    seen = []
    summary = await smoke.run(mode, params={"denoise": True, "predictions": True, "exploit_split": True,
                                            "reject": True},
                              inspect=lambda runs: seen.extend(p.read_text() for p in runs.glob("*/traces/*.jsonl")))
    assert summary["errors"] == 0 and summary["n"] == 3
    assert '"reject.on"' in "".join(seen)


def test_revise_op_without_the_switch_has_no_reject():
    assert "reject" not in ReviseOp.model_fields["op"].annotation.__args__
