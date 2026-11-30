"""The BioMysteryBench shell's output cap comes from the `shell_max_output` option."""

from sheldon.benchmarks.biomystery import BioMysteryBench
from sheldon.core.types import Task

TASK = Task(id="t", benchmark="biomysterybench", question="Which sample?", answer=None)


def test_shell_output_cap_defaults_to_40000_characters():
    assert BioMysteryBench(root=".").probes(TASK)[0].max_output == 40000


def test_shell_output_cap_is_set_by_option():
    probe = BioMysteryBench(root=".", shell_max_output=10000, shell_timeout=60).probes(TASK)[0]
    assert (probe.max_output, probe.timeout) == (10000, 60.0)
