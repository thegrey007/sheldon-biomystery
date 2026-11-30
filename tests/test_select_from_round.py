"""`select_from_round` sets the first round in which select chooses among the candidates."""

from __future__ import annotations

from types import SimpleNamespace

from sheldon.methods.sheldon import stages


def run_at(round_number: int, pending: int, **params):
    state = SimpleNamespace(of=lambda _status: list(range(pending)))
    return SimpleNamespace(round=round_number, state=state, param=lambda name, default=None: params.get(name, default))


def test_round_one_tests_everything_by_default():
    assert not stages.select_needed(run_at(1, 8, select_k=3))
    assert stages.select_needed(run_at(2, 8, select_k=3))


def test_select_from_round_one_chooses_in_round_one():
    assert stages.select_needed(run_at(1, 8, select_k=3, select_from_round=1))


def test_no_selection_when_candidates_fit_the_slots():
    assert not stages.select_needed(run_at(1, 3, select_k=3, select_from_round=1))
