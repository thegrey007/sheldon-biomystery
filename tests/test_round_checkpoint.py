"""Round checkpoints (`resume.write_checkpoint` / `resume.apply_checkpoint`): an interrupted task opens after its
newest checkpointed round with its state, plan, run fields, loop lists and spend."""

import json
from types import SimpleNamespace

from sheldon.core.budget import Budget
from sheldon.core.trace import Trace
from sheldon.core.types import Usage
from sheldon.methods.sheldon import resume
from sheldon.methods.sheldon.run import Run
from sheldon.methods.sheldon.state import State


def _run(tmp_path, keep_through_round=None, params=None):
    trace = Trace("t1", tmp_path / "traces" / "t1.jsonl", keep_through_round=keep_through_round)
    ctx = SimpleNamespace(trace=trace, budget=Budget(max_usd=None, max_calls=None), tools=None,
                          checkpoint_dir=tmp_path / "checkpoints" / "t1")
    task = SimpleNamespace(id="t1", question="q")
    params = params or {}
    return Run(ctx=ctx, task=task, param=lambda k, d=None: params.get(k, d))


def _finished_round(tmp_path, n):
    run = _run(tmp_path)
    run.state = State()
    run.round = n
    run.plan = None
    run.exploit_decisions = {"keep": ["h1"], "shelve": ["h2"]}
    run.analyses_reports = ["report one"]
    run.ctx.budget.spent = Usage(calls=7, cost_usd=0.25)
    run.ctx.trace.log("round.done", round=n)
    resume.write_checkpoint(run, Usage(calls=7, cost_usd=0.25), {"round_costs": [0.25], "interim": ["A"],
                                                                 "unchanged": []})
    return run


def test_the_checkpoint_names_the_round_and_keeps_the_loop_lists(tmp_path):
    _finished_round(tmp_path, 2)
    body = json.loads((tmp_path / "checkpoints" / "t1" / "round_2.json").read_text())
    assert body["round"] == 2
    assert body["loop"] == {"round_costs": [0.25], "interim": ["A"], "unchanged": []}
    assert body["fields"]["exploit_decisions"] == {"keep": ["h1"], "shelve": ["h2"]}


def test_a_restarted_task_opens_after_the_checkpointed_round(tmp_path):
    _finished_round(tmp_path, 2)
    run = _run(tmp_path, keep_through_round=2)
    rounds, body = resume.apply_checkpoint(run)
    assert rounds == 2 and run.round == 2
    assert run.exploit_decisions == {"keep": ["h1"], "shelve": ["h2"]}
    assert run.analyses_reports == ["report one"]
    assert run.ctx.budget.spent.calls == 7 and abs(run.ctx.budget.spent.cost_usd - 0.25) < 1e-9
    assert body["loop"]["interim"] == ["A"]


def test_no_restart_when_the_trace_kept_no_round(tmp_path):
    _finished_round(tmp_path, 2)
    run = _run(tmp_path, keep_through_round=None)
    assert resume.apply_checkpoint(run) == (0, None)
    assert run.round == 0


def test_no_restart_for_a_replay_of_another_run(tmp_path):
    _finished_round(tmp_path, 2)
    run = _run(tmp_path, keep_through_round=2, params={"resume_from": "other_run"})
    assert resume.apply_checkpoint(run) == (0, None)
