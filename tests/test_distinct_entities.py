"""`distinct_entities` (config 74): tests that differ by a name are not copies, in the picker or the clusters."""

from __future__ import annotations

from types import SimpleNamespace as NS

from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes


def _run(**params):
    return NS(param=lambda k, d=None: params.get(k, d), state=NS(hypotheses={}))


def _t(tid, q, m, measures):
    return NS(id=tid, question=q, method=m, measures=measures, rules=[], round=1)


def _gene(tid, g):
    return _t(tid, f"For {g}, is the KO-to-control mean-count ratio strong (below 0.4), moderate or none?",
              f"mean of KO over mean of control for {g} in raw_counts.tsv", f"KO-to-control mean-count ratio of {g}")


def _mass(tid, mz):
    return _t(tid, f"Is there an MS1 peak at m/z {mz} with intensity at least 1% of the 286.144 peak?",
              f"look for m/z {mz} in the MS1 scans", f"MS1 ion intensity at m/z {mz}")


def _transform(tid, how):
    return _t(tid, "Is the ratio of KO to control for ELF3 below 0.4?",
              f"ratio of means for ELF3 after {how} transform", "KO-to-control ratio of ELF3")


ON, OFF = _run(distinct_entities=True), _run()


def test_names_and_masses_are_not_one_measurement():
    for a, b in ((_gene("a", "ELF3"), _gene("b", "ANO2")), (_mass("a", "328.154"), _mass("b", "288.159"))):
        assert at.differ_by_name(a, b)
        assert not at.same_measure_t(ON, a, b)
        assert len(bayes._clusters(ON, [a, b])) == 2
    a, b = _mass("a", "328.154"), _mass("b", "288.159")
    assert at.same_measure_t(OFF, a, b) and len(bayes._clusters(OFF, [a, b])) == 1


def test_analysis_variants_stay_merged():
    a, b = _transform("a", "log"), _transform("b", "sqrt")
    assert not at.differ_by_name(a, b)
    assert at.same_measure_t(ON, a, b) and len(bayes._clusters(ON, [a, b])) == 1


def test_frozen_default_unchanged():
    a, b = _gene("a", "ELF3"), _gene("b", "ANO2")
    assert at.same_measure_t(OFF, a, b) == at.same_measure(at.measure_key(a), at.measure_key(b))
