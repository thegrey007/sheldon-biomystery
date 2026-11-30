"""`select_mode` (decay / support), `set_aside_cooldown: 0` and
`denoise_after_comparative`: how select chooses, the shelf, and where the
round's denoise check runs."""

from __future__ import annotations

from pathlib import Path

import pytest

from sheldon import smoke
from sheldon.methods.sheldon import denoise, selection
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import SelectOut
from sheldon.methods.sheldon.session import Session
from sheldon.methods.sheldon.stages import apply_select, select_step
from tests.test_handin_flow import FlowRun


def _run(**params):
    run = FlowRun(lambda p, t: None, {"select_k": 3, **params})
    denoise.configure(run)
    return run


def _hb028_round2(run):
    """Round 1: h1 tested and kept, h2 refined into h4, h3 split into h5 (shelved) and h6.
    Round 2: explore adds h7, h8, h9."""
    s = run.state
    h1, h2, h3 = (s.add(t, "w", "r", 1) for t in ("barth", "diabetes", "muscle wasting"))
    for h in (h1, h2, h3):
        s.tested(h, 1)
    h4 = s.refine(h2, "diabetes, heart and gastrocnemius only", "w", 1)
    s.shelve(h2, f"refined into {h4.id}", 1)
    h5, h6 = s.refine(h3, "muscle-primary part", "w", 1), s.refine(h3, "muscle lipid loss", "w", 1)
    s.shelve(h3, "split", 1)
    s.shelve(h5, "refuted part", 1)
    run.round = 2
    h7, h8, h9 = (s.add(t, "w", "r", 2) for t in ("mitochondrial", "cardiac injury", "batch artefact"))
    return dict(h1=h1, h4=h4, h6=h6, h7=h7, h8=h8, h9=h9)


# ---- the quota ----

@pytest.mark.parametrize(("round_i", "new_slots"), [(2, 2), (3, 1), (4, 0)])
def test_the_decay_gives_2_1_0_new_slots_of_3(round_i, new_slots):
    run = _run(select_mode="decay", select_decay={"e0": 0.667, "d": 0.4})
    s = run.state
    run.round = round_i - 1
    parent = s.add("tested claim", "w", "r", round_i - 1)
    s.tested(parent, round_i - 1)
    for i in range(3):  # three build-on candidates, so the quota is not lifted
        s.refine(parent, f"refinement {i}", "w", round_i - 1)
    run.round = round_i
    assert selection.quota(run) == new_slots


def test_slots_build_on_candidates_cannot_fill_go_to_new_ones():
    run = _run(select_mode="decay")
    s = run.state
    parent = s.add("tested claim", "w", "r", 3)
    s.tested(parent, 3)
    s.refine(parent, "the one refinement", "w", 3)
    run.round = 4  # the decay allows 0 new, but only one candidate builds on anything
    for t in ("new one", "new two", "new three"):
        s.add(t, "w", "r", 4)
    assert selection.quota(run) == 2


def test_new_is_explore_born_this_round_and_nothing_else():
    run = _run(select_mode="decay")
    h = _hb028_round2(run)
    assert [x.id for x in selection.candidates(run)[0]] == [h["h7"].id, h["h8"].id, h["h9"].id]
    assert {x.id for x in selection.candidates(run)[1]} == {h["h4"].id, h["h6"].id}
    old = run.state.add("an old claim", "w", "r", 1)
    run.state.shelve(old, "not selected in round 1", 1)
    run.state.revive(old, 2)
    assert not selection.is_new(run, old)  # revived counts as building on what was tested


# ---- the hand-in check and the trim ----

def test_the_form_is_sent_back_when_it_takes_too_many_new_ones():
    run = _run(select_mode="decay")
    h = _hb028_round2(run)
    need = selection.require(run)
    msg = need(SelectOut(chosen=[h["h9"].id, h["h7"].id, h["h8"].id]))
    assert msg and "at most 2 may be new" in msg and h["h4"].id in msg
    assert need(SelectOut(chosen=[h["h9"].id, h["h7"].id, h["h4"].id])) is None


def test_hb028_round_2_choice_is_held_to_two_new_and_one_build_on():
    run = _run(select_mode="decay")
    h = _hb028_round2(run)
    o = run.state.observe("stored fat up in heart and gastrocnemius", "", ["r1"], 1, "local",
                          [{"hypothesis": h["h4"].parent, "relation": "supports", "why": "w"}])
    o.tier = "robust"
    chosen = apply_select(run, SelectOut(chosen=[h["h9"].id, h["h7"].id, h["h8"].id]))
    assert chosen == [h["h9"].id, h["h7"].id, h["h4"].id]  # h4's parent is backed, h6's is not
    assert h["h8"].status == "shelved" and h["h6"].status == "shelved"
    quota = [kw for k, kw in run.events if k == "select.quota"]
    assert quota and quota[0]["dropped"] == [h["h8"].id] and quota[0]["filled"] == [h["h4"].id]


def test_off_and_support_never_trim():
    for mode in ("default", "support"):
        run = _run(select_mode=mode)
        h = _hb028_round2(run)
        picks = [h["h9"].id, h["h7"].id, h["h8"].id]
        assert apply_select(run, SelectOut(chosen=picks)) == picks
        assert selection.require(run) is None


def test_an_unknown_mode_is_refused():
    with pytest.raises(ValueError, match="select_mode"):
        selection.mode(_run(select_mode="greedy"))


# ---- what select is told ----

def _staged_select_text(run):
    step = select_step(run)
    p = render(step.template, **step.context)
    return p.system + "\n" + p.user


def test_the_prompts_per_mode():
    texts = {}
    for mode in ("default", "decay", "support"):
        run = _run(select_mode=mode)
        _hb028_round2(run)
        texts[mode] = _staged_select_text(run)
    assert "Spread across regions" in texts["default"] and "at most 2 of your choices" not in texts["default"]
    assert "at most 2 of your choices may be new" in texts["decay"] and "Spread across regions" in texts["decay"]
    sup = texts["support"]
    assert "the ones the evidence supports most" in sup
    for gone in ("Spread across regions", "at most", "new hypotheses", "leaves open"):
        assert gone not in sup.split("[user]")[0].split("## How to choose")[1]


def test_the_session_select_turn_per_mode():
    for mode, has, lacks in (("decay", "at most 2 of your choices", "most promising"),
                             ("support", "most promising candidates", "spread across regions")):
        run = _run(select_mode=mode, mode="session")
        _hb028_round2(run)
        step = Session(run).select_step()
        text = render(step.template, **step.context).user
        assert has in text and lacks not in text


def test_off_the_select_prompt_is_unchanged():
    run = _run()
    _hb028_round2(run)
    text = _staged_select_text(run)
    assert "- Choose at most 3. Fewer is fine" in text
    assert "may be new hypotheses" not in text and "most promising" not in text


# ---- the shelf and the denoise position ----

def test_with_no_cooldown_a_shelved_claim_is_offered_the_next_round():
    run = _run(reject=True, set_aside_cooldown=0)
    s = run.state
    h = s.add("claim", "w", "r", 2)
    s.shelve(h, "not selected in round 2", 2)
    assert h in s.eligible(3, 0, stagnating=False)
    assert h not in s.eligible(3, 3, stagnating=False)


def test_denoise_after_comparative_needs_denoise():
    assert denoise.after_comparative(_run(denoise=True, denoise_after_comparative=True))
    assert not denoise.after_comparative(_run(denoise_after_comparative=True))
    assert not denoise.after_comparative(_run(denoise=True))


@pytest.mark.parametrize("mode", ["staged", "session"])
async def test_the_loop_checks_after_comparative_and_runs_every_switch(mode):
    seen = []
    params = {"denoise": True, "predictions": True, "exploit_split": True, "reject": True,
              "select_mode": "decay", "set_aside_cooldown": 0, "denoise_after_comparative": True}
    summary = await smoke.run(mode, params=params,
                              inspect=lambda runs: seen.extend(p.read_text() for p in runs.glob("*/traces/*.jsonl")))
    assert summary["errors"] == 0 and summary["n"] == 3
    # in each trace, every round's comparative analysis comes before that round's denoise check
    import json  # noqa: PLC0415

    for text in seen:
        kinds = [(e.get("kind"), e.get("round")) for e in map(json.loads, text.splitlines())]
        for r in {rd for k, rd in kinds if k == "comparative_analysis.done"}:
            comp = kinds.index(("comparative_analysis.done", r))
            checks = [i for i, (k, rd) in enumerate(kinds) if k == "denoise.done" and rd == r]
            assert all(i > comp for i in checks)


def test_the_configs():
    from sheldon.core.config import Config  # noqa: PLC0415

    root = Path(__file__).resolve().parents[1] / "configs/biomysterybench"
    decay, support = (Config.load(root / f) for f in ("45_select_decay.yaml", "46_select_support.yaml"))
    for cfg in (decay, support):
        assert cfg.tasks == "recx4bsaa5zoxy3nv"
        assert cfg.params["set_aside_cooldown"] == 0 and cfg.params["denoise_after_comparative"] is True
        assert cfg.params["reject"] is True and cfg.params["denoise"] is True
    assert decay.params["select_mode"] == "decay" and support.params["select_mode"] == "support"
