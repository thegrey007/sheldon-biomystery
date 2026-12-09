"""`check_before_final`: one call with tools before the final step of `finalize: contenders`; its report goes to
the final step, and the analyses' reports come from the state or from the source run's trace."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

from sheldon.core.config import Config
from sheldon.core.types import Usage
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon import final_check, resume, stages
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.state import State
from tests.test_bayes import _bay, _four

ROOT = Path(__file__).resolve().parent.parent
REPORT = "## Leading answer\ntomato\n## Strongest rival\nC"


class StubEngine:
    """Records each call and answers every one with `text`."""

    def __init__(self, text: str = "Candidates: tomato, C.\nBest-supported answer: tomato") -> None:
        self.text = text
        self.calls: list[dict] = []

    async def run(self, ctx, prompt, *, system=None, max_steps=None, tag=""):
        self.calls.append({"prompt": prompt, "system": system, "max_steps": max_steps, "tag": tag})
        return SimpleNamespace(text=self.text, usage=Usage())


def _final(engine: StubEngine | None = None, **extra):
    run = _bay(finalize="contenders", **extra)
    _four(run)
    run.task.question = "Which fruit is it?"
    run.ctx = replace(run.ctx, engine=engine or StubEngine())
    return run


def _trace(run_dir: Path, task_id: str, lines: list[str]) -> None:
    (run_dir / "traces").mkdir(parents=True)
    (run_dir / "traces" / f"{task_id}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _event(analyst: int, text: str) -> str:
    return json.dumps({"kind": "multi_angle.report", "analyst": analyst, "chars": len(text), "text": text})


# ---- the switch ----

def test_off_makes_no_check_call_and_the_final_prompt_has_no_check_section():
    run = _final()
    assert not final_check.on(run) and run.check_report == ""
    step = stages.final_contenders_step(run)
    user = render(step.template, **step.context).user
    assert "Check before the final step" not in user
    plain = {k: v for k, v in step.context.items() if k not in ("check_report", "check_intro")}
    assert render(step.template, **plain) == render(step.template, **step.context)


async def test_on_asks_one_call_with_tools_and_keeps_its_report():
    engine = StubEngine()
    run = _final(engine, check_before_final=True, check_steps=7)
    run.state.analysis_reports = [REPORT]
    assert final_check.on(run)
    await final_check.check(run)
    [call] = engine.calls
    assert call["tag"] == "check_before_final" and call["max_steps"] == 7
    assert "tomato" in call["prompt"] and "Which fruit is it?" in call["prompt"]
    assert "%" in call["prompt"] and "----- Analysis 1 (folder angle_1)" in call["prompt"] and REPORT in call["prompt"]
    assert "Do not give orders to change a chance" in call["prompt"]
    assert run.check_report == engine.text


async def test_the_check_changes_no_chance_and_no_piece():
    run = _final(check_before_final=True)
    before = (ct.shares(run), {h.id: h.status for h in run.state.hypotheses.values()})
    await final_check.check(run)
    assert (ct.shares(run), {h.id: h.status for h in run.state.hypotheses.values()}) == before


async def test_the_report_is_in_the_final_prompt_in_its_own_section():
    run = _final(check_before_final=True)
    await final_check.check(run)
    off = render("finalize_contenders", **stages.final_contenders_step(_final()).context).user
    on = render("finalize_contenders", **stages.final_contenders_step(run).context).user
    assert on.startswith(off)
    assert "**Check before the final step**" in on
    assert final_check.SECTION_INTRO in on and run.check_report in on
    assert on.index("**Tests, in the order") < on.index("**Check before the final step**")


async def test_no_check_call_when_the_budget_is_spent():
    engine = StubEngine()
    run = _final(engine, check_before_final=True)
    run.ctx = replace(run.ctx, budget=SimpleNamespace(ok=lambda: False))
    await final_check.check(run)
    assert engine.calls == [] and run.check_report == ""


# ---- the analyses' reports ----

def test_the_state_keeps_the_reports_and_an_old_snapshot_has_none():
    s = State()
    s.analysis_reports = ["a", "b"]
    assert State.restore(s.snapshot()).analysis_reports == ["a", "b"]
    old = s.snapshot()
    del old["analysis_reports"]
    assert State.restore(old).analysis_reports == []


def test_the_analyses_keep_each_report_cut_to_the_report_size(monkeypatch):
    import asyncio

    from sheldon.methods import multi_angle

    long = "x" * (ct.REPORT_CHARS + 50) + "END"

    async def fake_run(task, ctx, **kw):
        return ([long, REPORT], "", Usage())

    monkeypatch.setattr(multi_angle, "run_analyses", fake_run)
    run = _final(contender_analyses=True)
    asyncio.run(ct.analyses(run))
    assert [len(r) for r in run.state.analysis_reports] == [ct.REPORT_CHARS, len(REPORT)]
    assert run.state.analysis_reports[0].endswith("END")
    assert State.restore(run.state.snapshot()).analysis_reports == run.state.analysis_reports


def test_a_trace_line_holding_two_objects_is_read(tmp_path):
    both = _event(1, "first") + _event(2, "second")
    _trace(tmp_path, "t", [json.dumps({"kind": "other"}), both, "not json", _event(3, "third")])
    assert final_check.reports_from_trace(tmp_path, "t") == ["first", "second", "third"]
    assert final_check.reports_from_trace(tmp_path, "missing") == []


async def test_reports_are_read_from_the_source_trace_when_the_state_has_none(tmp_path):
    _trace(tmp_path, "t", [_event(1, "alpha report"), _event(2, "beta report")])
    engine = StubEngine()
    run = _final(engine, check_before_final=True)
    run.resumed_dir = tmp_path
    assert run.state.analysis_reports == []
    await final_check.check(run)
    prompt = engine.calls[0]["prompt"]
    assert "alpha report" in prompt and "beta report" in prompt and "folders angle_1, angle_2" in prompt


async def test_the_state_reports_win_over_the_trace(tmp_path):
    _trace(tmp_path, "t", [_event(1, "from the trace")])
    engine = StubEngine()
    run = _final(engine, check_before_final=True)
    run.resumed_dir = tmp_path
    run.state.analysis_reports = ["from the state"]
    await final_check.check(run)
    assert "from the state" in engine.calls[0]["prompt"] and "from the trace" not in engine.calls[0]["prompt"]


def test_resume_remembers_the_source_run_directory(tmp_path, monkeypatch):
    run = _final(resume_from=str(tmp_path))

    def stop(run_dir, task_id):
        raise KeyError("stop")

    monkeypatch.setattr(resume, "_prediction", stop)
    try:
        resume.apply(run)
    except KeyError:
        pass
    assert run.resumed_dir == tmp_path


# ---- the config ----

def test_config_145():
    root = ROOT / "configs/biomysterybench"
    c = Config.load(root / "145_cl2_v5_analyses_check_replay_haiku_cli.yaml")
    base = Config.load(root / "121_cl2_v5_with_analyses_haiku_cli.yaml")
    assert c.max_rounds == 0 and c.tag == "exp323" and c.model == base.model == "claude-haiku-5-5"
    assert c.params["rounds"] == 0 and c.params["check_before_final"] is True
    assert "resume_from" not in c.params and c.params["finalize"] == "contenders"
    assert c.params["contender_analyses"] is True
    assert not base.params.get("check_before_final")


# ---- reuse of a source run's report, and the weighing text ----

async def test_a_replay_reuses_the_source_report_and_makes_no_call(tmp_path):
    engine = StubEngine()
    run = _final(engine, check_before_final=True, reuse_check_report=True)
    run.resumed_dir = tmp_path
    _trace(tmp_path, run.task.id, [json.dumps({"kind": "check_before_final", "chars": 3, "text": "old"}),
                                   json.dumps({"kind": "check_before_final", "chars": 4, "text": "last"})])
    await final_check.check(run)
    assert engine.calls == [] and run.check_report == "last"


async def test_with_no_source_report_the_check_runs(tmp_path):
    engine = StubEngine()
    run = _final(engine, check_before_final=True, reuse_check_report=True)
    run.resumed_dir = tmp_path
    _trace(tmp_path, run.task.id, [_event(1, REPORT)])
    await final_check.check(run)
    assert len(engine.calls) == 1 and run.check_report == engine.text


async def test_the_weighing_text_replaces_the_intro_only_when_on():
    plain, weigh = _final(check_before_final=True), _final(check_before_final=True, check_weigh_rules=True)
    for run in (plain, weigh):
        await final_check.check(run)
    off = render("finalize_contenders", **stages.final_contenders_step(plain).context).user
    on = render("finalize_contenders", **stages.final_contenders_step(weigh).context).user
    assert final_check.SECTION_INTRO in off and final_check.WEIGH_INTRO not in off
    assert final_check.WEIGH_INTRO in on and final_check.SECTION_INTRO not in on
    assert on.replace(final_check.WEIGH_INTRO, final_check.SECTION_INTRO) == off


def test_configs_146_and_147():
    root = ROOT / "configs/biomysterybench"
    c146 = Config.load(root / "146_cl2_v5_check_report_replay_haiku_cli.yaml")
    c147 = Config.load(root / "147_cl2_v5_check_weigh_replay_haiku_cli.yaml")
    assert c146.tag == "exp324" and c147.tag == "exp325"
    assert c146.params["reuse_check_report"] is True and not c146.params.get("check_weigh_rules")
    assert c147.params["check_weigh_rules"] is True and c147.params["check_before_final"] is True
    assert {k: v for k, v in c147.params.items() if k != "check_weigh_rules"} == c146.params


async def test_the_draft_call_sees_no_report_and_the_second_call_reads_draft_then_report(monkeypatch):
    from sheldon.methods.sheldon import loop
    from sheldon.methods.sheldon.run import Asked
    from sheldon.methods.sheldon.schemas import FinalContendersOut

    run = _final(check_before_final=True, check_after_draft=True)
    await final_check.check(run)
    seen = []

    async def fake_staged(r, step, tools=None):
        seen.append(step.context["check_report"])
        return Asked(FinalContendersOut(answer="C", reason="t4 shows C was given", confidence=0.6), Usage(), [], None)

    monkeypatch.setattr(loop, "staged", fake_staged)
    await loop.draft_before_report(run)
    assert seen == [""] and run.check_report
    assert run.check_draft == final_check.draft_text("C", "t4 shows C was given", 0.6)
    user = render("finalize_contenders", **stages.final_contenders_step(run).context).user
    assert user.index(final_check.REVISE_INTRO) < user.index("t4 shows C was given") < user.index(run.check_report)


def test_without_a_draft_the_intro_is_unchanged():
    run = _final(check_before_final=True, check_after_draft=True)
    assert final_check.section_intro(run) == final_check.SECTION_INTRO


def test_config_148():
    root = ROOT / "configs/biomysterybench"
    c146 = Config.load(root / "146_cl2_v5_check_report_replay_haiku_cli.yaml")
    c148 = Config.load(root / "148_cl2_v5_check_after_draft_replay_haiku_cli.yaml")
    assert c148.tag == "exp326" and c148.params["check_after_draft"] is True
    assert {k: v for k, v in c148.params.items() if k != "check_after_draft"} == c146.params


def test_the_findings_only_check_asks_for_no_answer():
    plain = final_check.check_prompt(_final(check_before_final=True), 30).user
    findings = final_check.check_prompt(_final(check_before_final=True, check_findings_only=True), 30).user
    assert "Best-supported answer" in plain and "Findings per candidate" not in plain
    assert "Findings per candidate" in findings and "Best-supported answer" not in findings
    assert "Do not choose an answer" in findings


def test_config_149():
    root = ROOT / "configs/biomysterybench"
    c145 = Config.load(root / "145_cl2_v5_analyses_check_replay_haiku_cli.yaml")
    c149 = Config.load(root / "149_cl2_v5_check_findings_replay_haiku_cli.yaml")
    assert c149.tag == "exp327" and c149.params["check_findings_only"] is True
    assert {k: v for k, v in c149.params.items() if k != "check_findings_only"} == c145.params


def test_the_item_values_heading_comes_only_with_its_switch():
    findings = final_check.check_prompt(_final(check_before_final=True, check_findings_only=True), 30).user
    items = final_check.check_prompt(_final(check_before_final=True, check_findings_only=True,
                                            check_item_values=True), 30).user
    assert "Per-item values" not in findings and "Per-item values" in items
    assert items.replace(items[items.index(", Per-item values"):items.index(").", items.index(", Per-item values")) + 1], "") == findings


def test_config_150():
    root = ROOT / "configs/biomysterybench"
    c149 = Config.load(root / "149_cl2_v5_check_findings_replay_haiku_cli.yaml")
    c150 = Config.load(root / "150_cl2_v5_check_item_values_replay_haiku_cli.yaml")
    assert c150.tag == "exp328" and c150.params["check_item_values"] is True
    assert {k: v for k, v in c150.params.items() if k != "check_item_values"} == c149.params


def test_the_all_items_clause_comes_only_with_its_switch():
    on = dict(check_before_final=True, check_findings_only=True, check_item_values=True)
    items = final_check.check_prompt(_final(**on), 30).user
    every = final_check.check_prompt(_final(**on, check_all_items=True), 30).user
    assert "a given value can be wrong" not in items and "a given value can be wrong" in every


def test_config_151():
    root = ROOT / "configs/biomysterybench"
    c150 = Config.load(root / "150_cl2_v5_check_item_values_replay_haiku_cli.yaml")
    c151 = Config.load(root / "151_cl2_v5_check_all_items_replay_haiku_cli.yaml")
    assert c151.tag == "exp329" and c151.params["check_all_items"] is True
    assert {k: v for k, v in c151.params.items() if k != "check_all_items"} == c150.params
