"""The SHELDON round check and the direct proof check with required conflict tests."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon.core.types import Task, Usage
from sheldon.methods.sheldon import loop
from sheldon.methods.sheldon.prompts import render


def test_round_check_prompt_carries_the_interim_answer():
    prompt = render("round_check", situation="Which sample is the mother?", answer="Sample_13, Sample_05",
                    o_regions="o1 chrX", hypotheses="h1 Sample_13 is the mother", observations="(none)",
                    tools=True, executable=False, seed="")
    assert "Sample_13, Sample_05" in prompt.user and "deciding" in prompt.system


class Budget:
    max_rounds = None
    spent = SimpleNamespace(cost_usd=0.0)

    def reason(self):
        return None

    def usd_left(self):
        return None

    def start_round(self):
        pass

    def ok(self):
        return True


def run_loop(monkeypatch, **params):
    calls: list[str] = []
    state = SimpleNamespace(close_round=lambda: None, best=lambda: None, of=lambda _s: [],
                            observations=[], snapshot=lambda: {})
    events: list[str] = []
    ctx = SimpleNamespace(budget=Budget(), benchmark=SimpleNamespace(),
                          trace=SimpleNamespace(log=lambda kind, **_kw: events.append(kind)))

    def make_run(ctx, task, param):
        return SimpleNamespace(ctx=ctx, task=task, param=param, state=state, round=0)

    async def round_staged(_run):
        calls.append("round")
        return Usage(calls=1), True

    async def interim_answer(_run):
        calls.append("interim")
        return "Sample_13", Usage(calls=1)

    async def staged(_run, step):
        calls.append(step.tag)
        return SimpleNamespace(parsed=None, usage=Usage(calls=1), retrievals=[])

    async def finalize(_run):
        calls.append("finalize")
        return ["Sample_13"], Usage(calls=1)

    async def nothing(_run):
        return Usage()

    monkeypatch.setattr(loop, "Run", make_run)
    monkeypatch.setattr(loop, "round_staged", round_staged)
    monkeypatch.setattr(loop, "interim_answer", interim_answer)
    monkeypatch.setattr(loop, "staged", staged)
    monkeypatch.setattr(loop, "finalize", finalize)
    monkeypatch.setattr(loop.stages, "round_check_step", lambda _run, answer: SimpleNamespace(tag="round_check"))
    monkeypatch.setattr(loop.stages, "apply_round_check",
                        lambda run, _out, _retrievals: run.ctx.trace.log("round_check.done"))
    monkeypatch.setattr(loop.resume, "apply", lambda _run: 0)
    monkeypatch.setattr(loop.stages, "plan", nothing)
    monkeypatch.setattr(loop.candidate_analysis, "measure_seed", nothing)
    task = Task(id="t", benchmark="b", question="Which sample is the mother?", answer=None)
    pred = asyncio.run(loop.Sheldon(**params).run(task, ctx))
    return calls, events, pred


def test_round_check_runs_after_every_round(monkeypatch):
    calls, events, pred = run_loop(monkeypatch, rounds=2, round_check=True)
    assert calls == ["round", "interim", "round_check", "round", "interim", "round_check", "finalize"]
    assert events.count("round_check.done") == 2 and pred.answer == "Sample_13"


def test_no_round_check_by_default(monkeypatch):
    calls, _events, _pred = run_loop(monkeypatch, rounds=2)
    assert calls == ["round", "round", "finalize"]


def test_open_conflicts_keeps_untested_and_kept_contradictions():
    from sheldon.methods.direct import open_conflicts

    check = ("CONFLICT 1: promoter share highest in 7-9 | TEST: none | OUTCOME: not resolved\n"
             "CONFLICT 2: depth differs | TEST: command 3, depth-matched CPM | OUTCOME: supports\n"
             "CONFLICT 3: shared signature 0.17 | TEST: command 4 | OUTCOME: contradicts\n"
             "Final answer:\nSample_4, Sample_5, Sample_6")
    pending = open_conflicts(check, "Final answer:\nSample_4, Sample_5, Sample_6")
    assert [p.split(":")[0] for p in pending] == ["CONFLICT 1", "CONFLICT 3"]
    changed = check.replace("Sample_4, Sample_5, Sample_6", "Sample_1, Sample_2, Sample_3")
    assert [p.split(":")[0] for p in open_conflicts(changed, "Sample_4, Sample_5, Sample_6")] == ["CONFLICT 1"]
    assert open_conflicts("no block here\nroot", "root")[0].startswith("(no CONFLICT lines")


def test_required_tests_send_one_follow_up_with_the_open_lines(monkeypatch):
    from sheldon.methods import direct as direct_method

    prompts = []

    async def fake_ask_with_notes(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return "anther", Usage(calls=1), "$ grep Bet_v_1 counts"

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        if tag == "proof-check":
            return "CONFLICT 1: root transporters high | TEST: none | OUTCOME: open\nanther", Usage(calls=1)
        return "CONFLICT 1: root transporters high | TEST: anther panel 67 reads | OUTCOME: contradicts\nroot", \
            Usage(calls=1)

    from tests.test_review import context

    monkeypatch.setattr(direct_method, "ask_with_notes", fake_ask_with_notes)
    monkeypatch.setattr(direct_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Which tissue?", answer=None)
    pred = asyncio.run(direct_method.Direct(proof_check=True, proof_check_required_tests=True).run(task, context()))
    assert [tag for tag, _ in prompts] == ["direct", "proof-check", "proof-check-follow-up"]
    assert "CONFLICT <n>" in prompts[1][1] and "root transporters high" in prompts[2][1]
    assert pred.answer.endswith("root") and pred.usage.calls == 3
