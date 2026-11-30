"""A cut shell output can keep its end (`tail_output`) as well as its start; off by default."""

import asyncio
import sys

import sheldon.core.probes as probes
from sheldon.benchmarks.biomystery import BioMysteryBench
from sheldon.core.probes import ShellProbe, run_bounded
from sheldon.core.types import Task


def test_run_bounded_returns_the_end_of_the_dropped_bytes():
    script = "import sys; sys.stdout.write('A' * 5000 + 'B' * 5000 + 'END'); sys.stderr.write('x' * 3000 + 'ERR')"
    tails = {}
    code, stdout, stderr, dropped = run_bounded([sys.executable, "-c", script], cwd=None, env=None, timeout=60.0,
                                                keep_bytes=1000, tail_bytes=100, tails=tails)
    assert code == 0 and stdout == "A" * 1000 and dropped == 9003 + 2003
    assert tails["stdout"] == "B" * 97 + "END" and tails["stderr"].endswith("ERR") and len(tails["stderr"]) == 100


def test_run_bounded_keeps_no_tail_by_default():
    tails = {}
    run_bounded([sys.executable, "-c", "print('A' * 5000)"], cwd=None, env=None, timeout=60.0, keep_bytes=1000,
                tails=tails)
    assert tails == {"stdout": "", "stderr": ""}


def fake_run(stdout, stderr, dropped, tails_out):
    def run(argv, *, cwd, env, timeout, keep_bytes, running=None, tail_bytes=0, tails=None):
        if tails is not None:
            tails.update(tails_out if tail_bytes else {"stdout": "", "stderr": ""})
        return 0, stdout, stderr, dropped
    return run


def test_probe_shows_head_and_tail_when_tail_output_is_set(monkeypatch, tmp_path):
    monkeypatch.setattr(probes, "run_bounded", fake_run("H" * 500, "", 9000, {"stdout": "T" * 50 + "LAST", "stderr": ""}))
    out = asyncio.run(ShellProbe(cwd=tmp_path, max_output=100, tail_output=40).run(command="x")).summary
    assert out.startswith("H" * 60) and out.endswith("T" * 36 + "LAST")
    assert "truncated" in out and "9000 bytes" in out


def test_probe_keeps_the_head_only_by_default(monkeypatch, tmp_path):
    monkeypatch.setattr(probes, "run_bounded", fake_run("H" * 500, "", 9000, {"stdout": "LAST", "stderr": ""}))
    out = asyncio.run(ShellProbe(cwd=tmp_path, max_output=100).run(command="x")).summary
    assert out.startswith("H" * 100) and "LAST" not in out and "truncated" in out


def test_probe_output_under_the_cap_is_whole(monkeypatch, tmp_path):
    monkeypatch.setattr(probes, "run_bounded", fake_run("short", "", 0, {"stdout": "", "stderr": ""}))
    assert asyncio.run(ShellProbe(cwd=tmp_path, max_output=100, tail_output=40).run(command="x")).summary == "short"


def test_biomystery_reads_shell_tail_output():
    task = Task(id="t", benchmark="biomysterybench", question="Which sample?", answer=None)
    assert BioMysteryBench(root=".").probes(task)[0].tail_output == 0
    probe = BioMysteryBench(root=".", shell_max_output=10000, shell_tail_output=7000).probes(task)[0]
    assert (probe.max_output, probe.tail_output) == (10000, 7000)
