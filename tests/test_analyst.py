import asyncio
from types import SimpleNamespace

from sheldon.core.types import Task, Usage
from sheldon.methods import get


class _Engine:
    def __init__(self, texts):
        self.texts, self.calls = list(texts), []

    async def run(self, ctx, prompt, *, system=None, max_steps=None, tag=""):
        self.calls.append(SimpleNamespace(prompt=prompt, tag=tag, max_steps=max_steps))
        return SimpleNamespace(text=self.texts.pop(0), usage=Usage())


def _ctx(engine):
    bench = SimpleNamespace(answer_format="Give the answer.", parse_answer=lambda text: text.strip().splitlines()[-1])
    return SimpleNamespace(get_engine=lambda: engine, benchmark=bench,
                           budget=SimpleNamespace(ok=lambda: True),
                           trace=SimpleNamespace(log=lambda *a, **k: None))


def _task():
    return Task(id="t1", benchmark="biomysterybench", question="Which gene?", answer=None)


def test_the_review_sees_the_report_and_gives_the_answer():
    engine = _Engine(["Report\nLeading answer: GENE_A", "Checked\nGENE_B"])
    pred = asyncio.run(get("analyst", analyse_steps=7, review_steps=5).run(_task(), _ctx(engine)))
    assert [c.tag for c in engine.calls] == ["analyse", "review"]
    assert [c.max_steps for c in engine.calls] == [7, 5]
    assert "Leading answer: GENE_A" in engine.calls[1].prompt
    assert pred.answer == "GENE_B"


def test_an_empty_review_falls_back_to_the_report():
    engine = _Engine(["Report\nGENE_A", ""])
    pred = asyncio.run(get("analyst").run(_task(), _ctx(engine)))
    assert pred.answer == "GENE_A"


def test_two_empty_calls_end_with_a_short_answer_call():
    engine = _Engine(["", "", "GENE_C"])
    pred = asyncio.run(get("analyst").run(_task(), _ctx(engine)))
    assert [c.tag for c in engine.calls] == ["analyse", "review", "answer_now"]
    assert pred.answer == "GENE_C"
