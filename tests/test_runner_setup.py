"""`runner_setup_notes` and `runner_setup_call`: what one test runner sets up in the shared workspace reaches the
runners after it, and one call can set up before a round's runners."""
from __future__ import annotations

from types import SimpleNamespace

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import AtomicResultOut, with_setup
from tests.test_atomic_tests import _draft, _write
from tests.test_bayes import _bay
from tests.test_contenders import _list


def _one(run):
    ids = _list(run, ["tomato", "apple", "pear"], group="fruit")
    rules = [{"when": "yes", "rule_out": [ids["tomato"]]}, {"when": "no", "rule_out": [ids["apple"]]}]
    [t] = _write(run, _draft("is the skin red?", rules))
    return t


def _text(step):
    p = render(step.template, **step.context)
    return p.system + p.user


def test_without_the_switch_the_runner_form_and_prompt_are_as_before():
    run = _bay()
    t = _one(run)
    step = at.run_step(run, t)
    assert step.schema is AtomicResultOut
    assert "setup" not in step.tool["input_schema"]["properties"]
    assert "Setup notes" not in _text(step)


def test_a_runner_note_reaches_the_next_runner_and_a_note_naming_a_piece_is_kept_from_a_blind_one():
    run = _bay(runner_setup_notes=True)
    seen = []
    run.ctx.trace = SimpleNamespace(log=lambda kind, **kw: seen.append(kind))
    t = _one(run)
    step = at.run_step(run, t)
    assert "setup" in step.tool["input_schema"]["properties"]
    form = with_setup(AtomicResultOut)(answer="yes", rule="r1", finding="printed 1",
                                       setup="saved ref/annotation.tsv (probe to gene) from the platform file")
    t.status = "picked"
    at.apply_answer(run, t, form, [])
    assert "atomic_tests.setup_note" in seen
    at.keep_setup_note(run, "t9", "the tomato rows are in work/tomato.tsv")
    [t2] = _write(run, _draft("is it sweet?", t.rules and [{"when": "yes", "rule_out": [t.rules[0]["rule_out"][0]]},
                                                           {"when": "no", "rule_out": [t.rules[1]["rule_out"][0]]}]))
    text = _text(at.run_step(run, t2))
    assert "ref/annotation.tsv" in text
    assert "tomato.tsv" not in text
    assert "tomato.tsv" in at.render_setup_notes(run, blind=False)


def test_the_notes_keep_the_newest_within_the_cap():
    run = _bay(runner_setup_notes=True, setup_notes_chars=120)
    _one(run)
    for i in range(10):
        at.keep_setup_note(run, f"t{i}", f"saved file number {i} in the workspace for reuse")
    text = at.render_setup_notes(run)
    assert "number 9" in text and "number 0" not in text


def test_the_setup_call_sees_the_tests_but_not_the_pieces():
    run = _bay(runner_setup_call=True)
    t = _one(run)
    step = at.setup_step(run, [t])
    text = _text(step)
    assert "is the skin red?" in text
    assert "apple" not in text and "pear" not in text
    assert step.tool["name"] == "submit_setup"
