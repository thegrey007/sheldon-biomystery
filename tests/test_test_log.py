"""`test_log`: the writer reads a plain record of the tests; `bayes_robust_only`: only robust results count."""

from __future__ import annotations

import json
from types import SimpleNamespace

import frozen_pipeline as fp

from sheldon import smoke
from sheldon.methods.sheldon import bayes, denoise, test_log
from sheldon.methods.sheldon.state import State

#: words that would mean the writer still sees updates or verdicts
LEAKS = ("**Tests already run**", "**Observations**", "robust for", "; chance", "rules out", "weakens",
         "removed [", "[judge", "refutes", "supports h")


def _state() -> State:
    s = State()
    for i, (tier, status, finding) in enumerate([("robust", "done", "ratio 2.17 (kd 16.2, ctrl 7.5)"),
                                                 ("fragile", "done", "x" * 2000),
                                                 ("", "unclear", "could not read the file")], start=1):
        t = s.add_atest(f"Question {i}?", f"method {i}", "yes/no",
                        [{"id": "r1", "when": "yes", "rule_out": ["h1"], "weaken": [], "then": "look at h1"},
                         {"id": "r2", "when": "no", "rule_out": [], "weaken": ["h2"], "then": ""}], round_i=1)
        t.status, t.answer, t.fired, t.finding = status, "no" if status == "done" else "", "r2", finding
        found, _ = s.observe_all(f"Test {t.id}: obs", "", [], 1, "test_run", [])
        t.observation = found[0].id
        found[0].tier = tier
    return s


def test_each_entry_is_the_test_and_what_was_found_only():
    log = test_log.render(_state(), chars=100)
    assert log.count("- [t") == 3
    t1, t2, t3 = log.split("\n- [")
    assert "Question 1?" in t1 and "method: method 1" in t1 and "answer: no" in t1
    assert "found: ratio 2.17" in t1 and "recheck held: yes" in t1
    assert "recheck held: no" in t2 and "[... cut]" in t2 and len(t2) < 400
    assert "answer: unclear" in t3 and "recheck held: not checked" in t3
    for word in ("r1", "r2", "rule", "h1", "h2", "look at", "robust", "fragile"):
        assert word not in log.replace("[t", ""), word


def test_bare_pieces_show_names_only():
    s = State()
    s.groups["g"] = "the gene"
    a, b = s.add("A is the gene", "", "", 1), s.add("B is the gene", "", "", 1)
    a.group, a.subject, b.group, b.subject = "g", "A", "g", "B"
    b.status, b.reason = "shelved", "ruled out by t3"
    full = s.render_pieces({a.id: 0.5}, label="chance")
    assert "robust for" in full and "chance 0.50" in full and "ruled out by t3" in full
    out = s.render_pieces({a.id: 0.5}, label="chance", bare=True)
    assert "A is the gene" in out and "B is the gene" not in out
    assert "chance" not in out and "robust for" not in out and "ruled out" not in out


def _run(tmp_path, **params):
    trace = SimpleNamespace(events=[])
    trace.log = lambda kind, **kw: trace.events.append((kind, kw))
    return SimpleNamespace(state=_state(), workspace=lambda: str(tmp_path), round=2,
                           param=lambda k, d=None: params.get(k, d), task=SimpleNamespace(id="t1"),
                           ctx=SimpleNamespace(trace=trace, tools=None))


def test_the_log_is_saved(tmp_path):
    run = _run(tmp_path, test_log=True)
    test_log.save(run, test_log.text(run))
    text = (tmp_path / "test_log.md").read_text()
    assert text.startswith("# Test log") and "recheck held: yes" in text
    assert any(k == "test_log.saved" for k, _ in run.ctx.trace.events)


def _check_run(tmp_path, tier: str, **params):
    run = _run(tmp_path, contender_update="bayes", **params)
    t = run.state.atests["t1"]
    t.status, t.fired = "done", "r2"
    rerun = SimpleNamespace(model_dump=lambda: {"variant": "v", "value": "2.17", "rule": "r2"})
    f = SimpleNamespace(reruns=[rerun] * 10, checks=[])
    denoise._reliability(run, run.state.observations[t.observation], f, tier, "printed 2.17", True)
    return run, t


def test_robust_only_zeroes_every_tier_but_robust(tmp_path):
    for tier, want in (("robust", True), ("fragile", False), ("unconfirmed", False)):
        run, t = _check_run(tmp_path, tier, bayes_robust_only=True)
        assert (t.reliability > 0) is want, tier
        assert (t in bayes.counted(run)) is want, tier
    run, t = _check_run(tmp_path, "fragile")
    assert t.reliability > 0 and t in bayes.counted(run)


def _user(call: dict) -> str:
    body = json.loads(call["text"])
    return "\n".join(m["content"] if isinstance(m["content"], str) else
                     "".join(b.get("text", "") for b in m["content"] if isinstance(b, dict))
                     for m in body.get("messages", []) if m.get("role") == "user")


async def test_the_writer_sees_the_task_the_pieces_and_the_log_only(tmp_path, monkeypatch):
    from sheldon.core import llm as llm_mod

    rec = fp.Recorder()
    real = llm_mod.FakeLLM

    class RecordingFakeLLM(real):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            rec.attach(self)

    # 8 run a round as in config 72; the scripted writer cannot write 12, so `n_tests` stays at 62a's 9
    params = {**fp.arm_params("62a"), "test_log": True, "bayes_robust_only": True, "contender_k": 8}
    smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = RecordingFakeLLM, fp.tools_for, fp.plain
    try:
        summary = await smoke.run("staged", params=params)
    finally:
        smoke.FakeLLM, smoke.scripted_tools_for, smoke.scripted = real, fp._ORIG_TOOLS, fp._ORIG_PLAIN
    assert not summary.get("errors")
    writers = [c for c in rec.calls if "submit_tests" in c["stage"]]
    assert writers
    for c in writers:
        user = _user(c)
        assert "**Test log**" in user and "**Live pieces**" in user
        for word in LEAKS:
            assert word not in user, word
    assert any("recheck held:" in _user(c) for c in writers)
