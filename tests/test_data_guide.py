"""`data_guide`: one call writes a guide to the data before the first list, and later stages are told about it."""

from __future__ import annotations

import json
from types import SimpleNamespace

import frozen_pipeline as fp

from sheldon import smoke
from sheldon.methods.sheldon import data_guide
from sheldon.methods.sheldon.schemas import DataGuideOut
from sheldon.methods.sheldon.state import State
from sheldon.methods.stage import Prompt

SUMMARY = "GUIDE-SUMMARY: the grids are in task.json; nothing needed translating."
SAVED = "GUIDE-SAVED"
#: where the scripted guide step saves its guide (the smoke's python tool runs outside the task workspace)
WS: list = []


def guide_tools(tag):
    base = fp.tools_for(tag)

    def r(prompt, tools):
        names = {t.get("name") for t in tools}
        if "submit_guide" in names:
            if SAVED not in prompt:
                code = (f"open({str(WS[0] / 'data_guide.md')!r}, 'w').write('# Files\\n- task.json: grids\\n# Links\\nnone\\n"
                        "# Lookups\\nnone needed\\n# What did not work\\nnothing\\n'); print('GUIDE-SAVED')")
                return {"name": "run_python", "input": {"code": code}}
            return {"name": "submit_guide", "input": {"summary": SUMMARY, "files": ["data_guide.md"]}}
        return base(prompt, tools)
    return r


async def _record(params: dict) -> list[dict]:
    from sheldon.core import llm as llm_mod

    rec = fp.Recorder()
    real = llm_mod.FakeLLM

    class RecordingFakeLLM(real):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            rec.attach(self)

    smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = RecordingFakeLLM, guide_tools, fp.plain
    try:
        summary = await smoke.run("staged", params=params)
    finally:
        smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = real, fp._ORIG_TOOLS, fp._ORIG_PLAIN
    assert not summary.get("errors")
    return rec.calls


def _user(call: dict) -> str:
    body = json.loads(call["text"])
    return "\n".join(m["content"] if isinstance(m["content"], str) else
                     "".join(b.get("text", "") for b in m["content"] if isinstance(b, dict))
                     for m in body.get("messages", []) if m.get("role") == "user")


async def test_the_guide_is_written_first_and_every_later_stage_is_told(tmp_path, monkeypatch):
    WS[:] = [tmp_path]
    monkeypatch.setattr(data_guide, "_ws", lambda run: tmp_path)
    calls = await _record({**fp.arm_params("62a"), "data_guide": True})
    by_task: dict[str, list[dict]] = {}
    for c in calls:
        by_task.setdefault(c["task"], []).append(c)
    for task, seq in by_task.items():
        stages = [c["stage"] for c in seq]
        guide = [i for i, s in enumerate(stages) if "submit_guide" in s]
        listing = [i for i, s in enumerate(stages) if "submit_contenders" in s]
        assert guide and listing and max(guide) < min(listing), task
        # the guide step itself is never told about a guide
        assert all("**Data guide**" not in _user(seq[i]) for i in guide)
        later = [c for c in seq if "submit_guide" not in c["stage"] and "PlanOut" not in c["stage"]]
        for c in later:
            user = _user(c)
            if "submit_tests" in c["stage"]:
                assert "use it when you decide on the tests" in user and SUMMARY in user
            if "submit_test_result" in c["stage"] or "submit_denoise" in c["stage"] or "submit_contenders" in c["stage"]:
                assert "use its lookups instead of looking things up again" in user and SUMMARY in user
            if "RuleJudge" in c["stage"]:
                assert "make sense of the tests" in user and "- task.json: grids" in user
            if "submit_final" in c["stage"] or "FinalContenders" in c["stage"]:
                assert "go there first" in user
        assert any("RuleJudge" in c["stage"] for c in seq)
        assert any("submit_tests" in c["stage"] for c in seq)


def _run(tmp_path, **params):
    trace = SimpleNamespace(events=[])
    trace.log = lambda kind, **kw: trace.events.append((kind, kw))
    return SimpleNamespace(state=State(), workspace=lambda: str(tmp_path), round=1,
                           param=lambda k, d=None: params.get(k, d), situation=lambda: "THE TASK",
                           task=SimpleNamespace(question="THE TASK", id="t1"),
                           ctx=SimpleNamespace(trace=trace, tools=None))


def test_a_missing_guide_is_sent_back_once(tmp_path):
    run = _run(tmp_path, data_guide=True)
    check = data_guide._need(run)
    first = check(DataGuideOut(summary="s", files=["data_guide.md", "nope.tsv"]))
    assert "not saved" in first and "nope.tsv" in first
    assert check(DataGuideOut(summary="s")) is None
    (tmp_path / "data_guide.md").write_text("# Files\n")
    assert data_guide._need(run)(DataGuideOut(summary="s", files=["data_guide.md"])) is None


def test_the_blocks_sit_after_the_task_and_the_judge_text_is_capped(tmp_path):
    run = _run(tmp_path, data_guide=True, data_guide_chars=10)
    (tmp_path / "data_guide.md").write_text("0123456789ABCDEF")
    (tmp_path / "data_guide.lookups").write_text("")
    data_guide.apply(run, DataGuideOut(summary="SUM"))
    out = data_guide.extend(run, "tests", Prompt(system="s", user="**Task**\n\nTHE TASK\n\n**Live pieces**\n\nx"))
    assert out.user.index("THE TASK") < out.user.index("**Data guide**") < out.user.index("**Live pieces**")
    assert "SUM" in out.user and "lookup table" not in out.user
    judged = data_guide.block(run, "rule_judge")
    assert "0123456789\n[... the guide is cut here; 6 more characters" in judged
    assert data_guide.block(run, "plan") == "" and data_guide.block(run, "data_guide") == ""
    off = _run(tmp_path)
    off.state = run.state
    assert data_guide.block(off, "tests") == ""


def test_the_guide_survives_resume(tmp_path):
    run = _run(tmp_path, data_guide=True)
    (tmp_path / "data_guide.md").write_text("# Files\n")
    (tmp_path / "data_guide_lookups.tsv").write_text("a\tb\n")
    data_guide.apply(run, DataGuideOut(summary="SUM", files=["data_guide.md"]))
    back = State.restore(json.loads(json.dumps(run.state.snapshot())))
    assert back.data_guide["summary"] == "SUM" and back.data_guide["lookups"] is True
    assert "data_guide" not in State().snapshot()


def test_under_no_answer_a_guide_that_guesses_is_sent_back_then_cleaned(tmp_path):
    run = _run(tmp_path, data_guide=True, data_guide_no_answer=True)
    (tmp_path / "data_guide.md").write_text("# Files\n- m.csv: one row per gene.\n- Answer implied by the data: X.\n")
    problem = data_guide._need(run)(DataGuideOut(summary="One file. The most likely source is X."))
    assert "never give the answer" in problem and "Answer implied" in problem and "most likely" in problem
    data_guide.apply(run, DataGuideOut(summary="One file. The most likely source is X."))
    assert run.state.data_guide["summary"] == "One file."
    assert "Answer" not in (tmp_path / "data_guide.md").read_text()
    assert "one row per gene" in run.state.data_guide["text"]
    assert any(k == "data_guide.opinion_removed" for k, _ in run.ctx.trace.events)


def test_without_no_answer_the_guide_is_kept_as_written(tmp_path):
    run = _run(tmp_path, data_guide=True)
    (tmp_path / "data_guide.md").write_text("# Files\nAnswer implied: X.\n")
    assert data_guide._need(run)(DataGuideOut(summary="The answer is X.")) is None
    data_guide.apply(run, DataGuideOut(summary="The answer is X."))
    assert run.state.data_guide["summary"] == "The answer is X."


async def test_until_live_keeps_going_past_the_round_cap_until_few_are_live(tmp_path, monkeypatch):
    """`until_live`: at least `min_rounds` rounds, then on until that many or fewer pieces are live."""
    WS[:] = [tmp_path]
    monkeypatch.setattr(data_guide, "_ws", lambda run: tmp_path)
    from sheldon.core import llm as llm_mod
    from sheldon.core.trace import Trace

    events = []
    real_log = Trace.log

    def log(self, kind, **kw):
        events.append((kind, kw))
        return real_log(self, kind, **kw)
    monkeypatch.setattr(Trace, "log", log)
    params = {**fp.arm_params("62a"), "until_live": 3, "min_rounds": 2, "until_max_rounds": 4}
    smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = llm_mod.FakeLLM, guide_tools, fp.plain
    try:
        summary = await smoke.run("staged", params=params)
    finally:
        smoke.scripted_tools_for, smoke.scripted = fp._ORIG_TOOLS, fp._ORIG_PLAIN
    assert not summary.get("errors")
    checks = [kw for k, kw in events if k == "until_live.check"]
    assert checks and max(c["round"] for c in checks) <= 4
    finals = [kw for k, kw in events if k == "sheldon.final"]
    for f in finals:
        assert f["stop_reason"] in ("until_live", "max_rounds", "nothing_to_test") or f["stop_reason"].startswith("budget")
        if f["stop_reason"] == "until_live":
            assert f["round"] >= 2
    assert not any(k == "until_live.check" for k, kw in events if kw.get("round", 0) > 4)
