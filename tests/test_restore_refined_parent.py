"""`restore_refined_parent`: a parent shelved behind a refinement that select drops untested is kept again;
off by default."""

from types import SimpleNamespace

from sheldon.methods.sheldon import stages
from sheldon.methods.sheldon.schemas import SelectOut
from sheldon.methods.sheldon.state import PENDING, SHELVED, TESTED, State


class Trace:
    def __init__(self):
        self.events = []

    def log(self, kind, **kw):
        self.events.append((kind, kw))


def fake_run(on):
    state = State()
    parent = state.add("Sample 3 is the tumour", "r", "", 1)
    child = state.refine(parent, "Sample 3 is the metastatic tumour", "narrower", 1)
    state.shelve(parent, f"refined into {child.id}", 1)
    other = state.add("Sample 5 is the tumour", "r", "", 2)
    params = {"restore_refined_parent": on, "select_k": 1}
    run = SimpleNamespace(state=state, round=2, param=lambda k, d=None: params.get(k, d),
                          ctx=SimpleNamespace(trace=Trace()))
    return run, parent, child, other


def test_unselected_refinement_gives_the_parent_back():
    run, parent, child, other = fake_run(True)
    assert stages.apply_select(run, SelectOut(chosen=[other.id])) == [other.id]
    assert child.status == SHELVED and parent.status == TESTED
    assert parent.reason == f"kept: refinement {child.id} was not selected"
    assert run.ctx.trace.events[-1][1]["restored"] == [parent.id]


def test_selected_refinement_leaves_the_parent_shelved():
    run, parent, child, other = fake_run(True)
    stages.apply_select(run, SelectOut(chosen=[child.id]))
    assert child.status == PENDING and parent.status == SHELVED


def test_off_by_default_and_other_shelves_untouched():
    run, parent, child, other = fake_run(False)
    stages.apply_select(run, SelectOut(chosen=[other.id]))
    assert parent.status == SHELVED and run.ctx.trace.events[-1][1]["restored"] == []
    run, parent, child, other = fake_run(True)
    parent.reason = "refuted by o3"
    stages.apply_select(run, SelectOut(chosen=[other.id]))
    assert parent.status == SHELVED
