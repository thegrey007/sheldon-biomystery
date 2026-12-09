import asyncio
from types import SimpleNamespace

from sheldon.core.types import Usage
from sheldon.methods import get
from tests.test_analyst import _ctx, _Engine, _task


def test_each_analysis_gets_its_own_angle_and_folder_and_the_check_sees_every_report():
    engine = _Engine(["R1\nLeading answer: GENE_A", "R2\nLeading answer: GENE_B", "R3\nLeading answer: GENE_A",
                      "Checked\nGENE_A"])
    pred = asyncio.run(get("multi_angle", analyse_steps=7, check_steps=5).run(_task(), _ctx(engine)))
    assert [c.tag for c in engine.calls] == ["analyse_1", "analyse_2", "analyse_3", "check"]
    assert [c.max_steps for c in engine.calls] == [7, 7, 7, 5]
    for i, c in enumerate(engine.calls[:3]):
        assert f"angle_{i + 1}/" in c.prompt
    assert len({c.prompt for c in engine.calls[:3]}) == 3
    assert "R1" not in engine.calls[1].prompt and "R2" not in engine.calls[2].prompt
    assert all(r in engine.calls[3].prompt for r in ("R1", "R2", "R3"))
    assert pred.answer == "GENE_A"


def test_frames_set_the_number_of_analyses():
    engine = _Engine(["R1\nX", "R2\nY", "Checked\nY"])
    pred = asyncio.run(get("multi_angle", frames=["angle one", "angle two"]).run(_task(), _ctx(engine)))
    assert [c.tag for c in engine.calls] == ["analyse_1", "analyse_2", "check"]
    assert "angle two" in engine.calls[1].prompt
    assert pred.answer == "Y"


def test_an_empty_check_falls_back_to_the_first_report():
    engine = _Engine(["R1\nGENE_A", "R2\nGENE_B", "R3\nGENE_C", ""])
    assert asyncio.run(get("multi_angle").run(_task(), _ctx(engine))).answer == "GENE_A"


def test_all_empty_calls_end_with_a_short_answer_call():
    engine = _Engine(["", "", "", "", "GENE_C"])
    pred = asyncio.run(get("multi_angle").run(_task(), _ctx(engine)))
    assert engine.calls[-1].tag == "answer_now"
    assert pred.answer == "GENE_C"


class _ToolsEngine:
    def __init__(self, texts):
        self.texts, self.calls = list(texts), []

    async def run(self, ctx, prompt, *, system=None, max_steps=None, tag=""):
        self.calls.append(SimpleNamespace(prompt=prompt, tag=tag, tools=ctx.tools))
        return SimpleNamespace(text=self.texts.pop(0), usage=Usage())


def _ctx_with_tools(engine):
    ctx = _ctx(engine)
    ctx.tools = "probes"
    return ctx


def test_the_contract_call_has_no_tools_and_every_later_call_reads_it():
    engine = _ToolsEngine(["Primary reading: per-sample mean", "R1\nA", "R2\nB", "R3\nA", "Checked\nA"])
    pred = asyncio.run(get("multi_angle", contract=True).run(_task(), _ctx_with_tools(engine)))
    assert [c.tag for c in engine.calls] == ["contract", "analyse_1", "analyse_2", "analyse_3", "check"]
    assert engine.calls[0].tools is None
    assert all(c.tools == "probes" for c in engine.calls[1:])
    assert all("Primary reading: per-sample mean" in c.prompt for c in engine.calls[1:4])
    assert pred.answer == "A"


def test_without_the_switches_there_is_no_contract_call_and_no_reading():
    engine = _ToolsEngine(["R1\nA", "R2\nB", "R3\nA", "Checked\nA"])
    asyncio.run(get("multi_angle").run(_task(), _ctx_with_tools(engine)))
    assert engine.calls[0].tag == "analyse_1"
    assert "How to read the question" not in engine.calls[0].prompt


def test_the_rival_check_sees_the_reading_and_every_report_and_no_first_analyst_rule():
    engine = _ToolsEngine(["Primary reading: pooled", "R1\nA", "R2\nB", "R3\nC", "Checked\nB"])
    asyncio.run(get("multi_angle", contract=True, check_rivals=True).run(_task(), _ctx_with_tools(engine)))
    check = engine.calls[-1].prompt
    assert "Primary reading: pooled" in check and "strongest rival" in check
    assert all(r in check for r in ("R1", "R2", "R3"))
    assert "first analyst" not in check


class _NamedEngine(_ToolsEngine):
    def __init__(self, name, texts, log):
        super().__init__(texts)
        self.name, self.log = name, log

    async def run(self, ctx, prompt, *, system=None, max_steps=None, tag=""):
        self.log.append((self.name, tag, max_steps, prompt))
        return SimpleNamespace(text=self.texts.pop(0), usage=Usage())


def test_the_check_can_run_on_its_own_engine_and_the_analyses_stay_on_the_runs(monkeypatch):
    log = []
    run_engine = _NamedEngine("run", ["Primary reading: pooled", "R1\nA", "R2\nB", "R3\nA"], log)
    strong = _NamedEngine("strong", ["Checked\nB"], log)
    monkeypatch.setattr("sheldon.methods.multi_angle.stage_engine", lambda ctx, param, stage: strong)
    pred = asyncio.run(get("multi_angle", contract=True, check_rivals=True, check_engine="claude-cli",
                           check_steps=4).run(_task(), _ctx_with_tools(run_engine)))
    assert [(n, t) for n, t, _, _ in log] == [("run", "contract"), ("run", "analyse_1"), ("run", "analyse_2"),
                                             ("run", "analyse_3"), ("strong", "check")]
    assert log[-1][2] == 4
    assert pred.answer == "B"


def test_answer_rules_reading_as_hypothesis_and_check_items_reach_the_prompts():
    engine = _ToolsEngine(["Primary reading: pooled", "R1\nA", "R2\nB", "R3\nC", "Checked\nB"])
    asyncio.run(get("multi_angle", contract=True, check_rivals=True, answer_rules=True, reading_as_hypothesis=True,
                    check_items=True).run(_task(), _ctx_with_tools(engine)))
    first, check = engine.calls[1].prompt, engine.calls[-1].prompt
    assert "Never answer that it cannot be determined" in first and "Never answer" in check
    assert "Treat it as a hypothesis" in first and "Primary reading: pooled" in first
    assert "does not decide against what the data show" in check
    assert "decide each part" in check


def test_without_the_new_switches_the_prompts_are_unchanged():
    engine = _ToolsEngine(["Primary reading: pooled", "R1\nA", "R2\nB", "R3\nC", "Checked\nB"])
    asyncio.run(get("multi_angle", contract=True, check_rivals=True).run(_task(), _ctx_with_tools(engine)))
    check = engine.calls[-1].prompt
    assert "Never answer" not in check and "decide each part" not in check
    assert "the primary reading and the usual practice of the field favour" in check


def test_check_report_evidence_and_same_arguments_reach_only_the_check():
    engine = _ToolsEngine(["Primary reading: pooled", "R1\nA", "R2\nB", "R3\nC", "Checked\nB"])
    asyncio.run(get("multi_angle", contract=True, check_rivals=True, check_report_evidence=True,
                    same_arguments_for_all=True).run(_task(), _ctx_with_tools(engine)))
    analyses, check = [c.prompt for c in engine.calls[1:4]], engine.calls[-1].prompt
    assert "check the evidence that its report gives" in check and "Treat every candidate the same way" in check
    assert not any("Treat every candidate the same way" in a or "evidence that its report gives" in a for a in analyses)


def test_without_the_evidence_switches_the_check_has_neither_rule():
    engine = _ToolsEngine(["Primary reading: pooled", "R1\nA", "R2\nB", "R3\nC", "Checked\nB"])
    asyncio.run(get("multi_angle", contract=True, check_rivals=True).run(_task(), _ctx_with_tools(engine)))
    check = engine.calls[-1].prompt
    assert "evidence that its report gives" not in check and "Treat every candidate the same way" not in check
