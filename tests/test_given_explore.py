"""`resume_explore_statements`: in the first round after a resume, given statements replace the explore call."""

from types import SimpleNamespace

from sheldon.methods.sheldon import stages
from sheldon.methods.sheldon.state import PENDING, State
from tests.test_restore_refined_parent import Trace


def fake_run(round_i=5, resumed=4, task_id="hb030", **params):
    state = State()
    state.add("Sample 3 is the tumour", "r", "", 1)
    return SimpleNamespace(state=state, round=round_i, resumed=resumed, task=SimpleNamespace(id=task_id),
                           param=lambda k, d=None: params.get(k, d), ctx=SimpleNamespace(trace=Trace()))


GIVEN = {"hb030": ["Sample 7 is the tumour", "  ", "Sample 3 is the tumour"]}


def test_first_resumed_round_gives_the_statements():
    run = fake_run(resume_explore_statements=GIVEN)
    out = stages.given_explore(run)
    assert [d.statement for d in out.hypotheses] == ["Sample 7 is the tumour", "Sample 3 is the tumour"]
    result = stages.apply_explore(run, out, [])
    new = [run.state.hypotheses[h] for h in result["added"]]
    assert [h.statement for h in new] == ["Sample 7 is the tumour"] and new[0].status == PENDING
    assert result["duplicates"] == ["Sample 3 is the tumour"]


def test_no_statements_outside_the_first_resumed_round():
    assert stages.given_explore(fake_run()) is None
    assert stages.given_explore(fake_run(round_i=6, resume_explore_statements=GIVEN)) is None
    assert stages.given_explore(fake_run(round_i=1, resumed=0, resume_explore_statements=GIVEN)) is None
    assert stages.given_explore(fake_run(task_id="hb047", resume_explore_statements=GIVEN)) is None
