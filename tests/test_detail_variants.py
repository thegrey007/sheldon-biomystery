"""`detail_variants` n: from round 2, n variants of the leading kept claim, each with one detail changed, are
tested beside the round's own choice; off by default."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon.core.types import Usage
from sheldon.methods.sheldon import loop, stages
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.run import Asked
from sheldon.methods.sheldon.schemas import DetailVariant, DetailVariantsOut
from sheldon.methods.sheldon.state import PENDING, SHELVED, TESTED, State


class Trace:
    def __init__(self):
        self.events = []

    def log(self, kind, **kw):
        self.events.append((kind, kw))


def fake_run(n, round_i=2):
    state = State()
    kept = state.add("The tumour sample is sample 3", "r", "", 1)
    kept.status = TESTED
    gone = state.add("The tumour sample is sample 5", "r", "", 1)
    gone.status = SHELVED
    params = {"detail_variants": n}
    return SimpleNamespace(state=state, round=round_i, param=lambda k, d=None: params.get(k, d),
                           ctx=SimpleNamespace(trace=Trace())), kept


def out(*pairs):
    return DetailVariantsOut(variants=[DetailVariant(statement=s, detail=d) for s, d in pairs])


def test_variants_are_filed_as_pending_refinements_up_to_n():
    run, kept = fake_run(2)
    ids = stages.apply_detail_variants(run, out(("Sample 3 and sample 4", "a part added"),
                                                ("The tumour sample is sample 3", "repeat"),
                                                ("Sample 3, metastatic", "narrower"),
                                                ("Sample 2", "a third one")), kept)
    filed = [run.state.hypotheses[i] for i in ids]
    assert [h.statement for h in filed] == ["Sample 3 and sample 4", "Sample 3, metastatic"] or \
        [h.statement for h in filed] == ["Sample 3 and sample 4"]
    assert all(h.status == PENDING and h.parent == kept.id and h.born == 2 for h in filed)
    assert len(ids) <= 2 and run.ctx.trace.events[0][0] == "detail_variants.done"


def test_leader_is_the_best_kept_claim_and_none_without_one():
    run, kept = fake_run(2)
    assert stages.variants_leader(run) is kept
    kept.status = SHELVED
    assert stages.variants_leader(run) is None


def test_prompt_renders():
    p = render("detail_variants", question="Which sample?", answer_hint="One sample id.", n=2,
               leader="- [h1] sample 3", evidence="none", others="- [h1] sample 3")
    assert "exactly one detail" in p.system and "at most 2" in p.system and "[h1] sample 3" in p.user


def round_with(monkeypatch, n, round_i):
    run, kept = fake_run(n, round_i)
    tested: list[list[str]] = []
    templates: list[str] = []

    async def staged(_run, step, tools=None):
        templates.append(step.template)
        if step.template == "detail_variants":
            return Asked(parsed=out(("Sample 3 and sample 4", "a part added")), usage=Usage(calls=1))
        return Asked(parsed=None, usage=Usage(calls=1))

    async def run_all(_run, chosen):
        tested.append(list(chosen))
        return Usage()

    monkeypatch.setattr(loop, "staged", staged)
    monkeypatch.setattr(loop.candidate_analysis, "run_all", run_all)
    monkeypatch.setattr(loop.stages, "detail_variants_step",
                        lambda _r, leader: SimpleNamespace(template="detail_variants", leader=leader))
    for name, value in (("merge_needed", lambda _r: []), ("explore_step", lambda _r: SimpleNamespace(template="explore")),
                        ("apply_explore", lambda *_a: {}), ("explore_independent", lambda _r: False),
                        ("select_needed", lambda _r: False), ("resumed_targets", lambda _r: []),
                        ("comparative_analysis_step", lambda _r: SimpleNamespace(template="comparative_analysis")),
                        ("apply_comparative_analysis", lambda *_a: []),
                        ("exploit_step", lambda _r: SimpleNamespace(template="exploit")),
                        ("shelve_check_on", lambda _r: False), ("apply_exploit", lambda *_a: {})):
        monkeypatch.setattr(loop.stages, name, value)
    asyncio.run(loop.round_staged(run))
    return templates, tested, run


def test_round_two_tests_the_variant(monkeypatch):
    templates, tested, run = round_with(monkeypatch, 1, 2)
    assert "detail_variants" in templates
    assert [run.state.hypotheses[i].statement for i in tested[0]] == ["Sample 3 and sample 4"]


def test_round_one_and_off_ask_nothing(monkeypatch):
    for n, r in ((1, 1), (0, 2)):
        templates, tested, _run = round_with(monkeypatch, n, r)
        assert "detail_variants" not in templates and tested == []


def test_step_has_no_tools_and_shows_the_leader(monkeypatch):
    run, kept = fake_run(2)
    monkeypatch.setattr(stages, "final_question", lambda _r: ("Which sample?", "One sample id."))
    step = stages.detail_variants_step(run, kept)
    assert step.template == "detail_variants" and step.allow_search is False and step.steps == 1
    assert kept.id in step.context["leader"] and step.context["n"] == 2
