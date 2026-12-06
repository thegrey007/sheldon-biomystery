import asyncio
from types import SimpleNamespace

from sheldon.core.types import Usage
from sheldon.methods import get
from tests.test_analyst import _ctx, _Engine, _task


def test_each_analysis_gets_its_own_angle_and_folder_and_the_check_sees_every_report():
    engine = _Engine(["R1\nLeading answer: GENE_A", "R2\nLeading answer: GENE_B", "R3\nLeading answer: GENE_A",
                      "Checked\nGENE_A"])
    pred = asyncio.run(get("panel", analyse_steps=7, check_steps=5).run(_task(), _ctx(engine)))
    assert [c.tag for c in engine.calls] == ["analyse_1", "analyse_2", "analyse_3", "check"]
    assert [c.max_steps for c in engine.calls] == [7, 7, 7, 5]
    for i, c in enumerate(engine.calls[:3]):
        assert f"panel_{i + 1}/" in c.prompt
    assert len({c.prompt for c in engine.calls[:3]}) == 3
    assert "R1" not in engine.calls[1].prompt and "R2" not in engine.calls[2].prompt
    assert all(r in engine.calls[3].prompt for r in ("R1", "R2", "R3"))
    assert pred.answer == "GENE_A"


def test_frames_set_the_number_of_analyses():
    engine = _Engine(["R1\nX", "R2\nY", "Checked\nY"])
    pred = asyncio.run(get("panel", frames=["angle one", "angle two"]).run(_task(), _ctx(engine)))
    assert [c.tag for c in engine.calls] == ["analyse_1", "analyse_2", "check"]
    assert "angle two" in engine.calls[1].prompt
    assert pred.answer == "Y"


def test_an_empty_check_falls_back_to_the_first_report():
    engine = _Engine(["R1\nGENE_A", "R2\nGENE_B", "R3\nGENE_C", ""])
    assert asyncio.run(get("panel").run(_task(), _ctx(engine))).answer == "GENE_A"


def test_all_empty_calls_end_with_a_short_answer_call():
    engine = _Engine(["", "", "", "", "GENE_C"])
    pred = asyncio.run(get("panel").run(_task(), _ctx(engine)))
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
    pred = asyncio.run(get("panel", contract=True).run(_task(), _ctx_with_tools(engine)))
    assert [c.tag for c in engine.calls] == ["contract", "analyse_1", "analyse_2", "analyse_3", "check"]
    assert engine.calls[0].tools is None
    assert all(c.tools == "probes" for c in engine.calls[1:])
    assert all("Primary reading: per-sample mean" in c.prompt for c in engine.calls[1:4])
    assert pred.answer == "A"


def test_without_the_switches_there_is_no_contract_call_and_no_reading():
    engine = _ToolsEngine(["R1\nA", "R2\nB", "R3\nA", "Checked\nA"])
    asyncio.run(get("panel").run(_task(), _ctx_with_tools(engine)))
    assert engine.calls[0].tag == "analyse_1"
    assert "How to read the question" not in engine.calls[0].prompt


def test_the_rival_check_sees_the_reading_and_every_report_and_no_first_analyst_rule():
    engine = _ToolsEngine(["Primary reading: pooled", "R1\nA", "R2\nB", "R3\nC", "Checked\nB"])
    asyncio.run(get("panel", contract=True, check_rivals=True).run(_task(), _ctx_with_tools(engine)))
    check = engine.calls[-1].prompt
    assert "Primary reading: pooled" in check and "strongest rival" in check
    assert all(r in check for r in ("R1", "R2", "R3"))
    assert "first analyst" not in check
