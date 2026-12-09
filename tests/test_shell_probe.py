import asyncio
import os
import shutil

import pytest

from sheldon.core.probes import ShellProbe


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_command_that_reads_stdin_ends_at_once(tmp_path):
    probe = ShellProbe(cwd=tmp_path, timeout=30.0)
    # On Windows, CreateProcess finds "bash" in System32 (WSL) before PATH, and a cold WSL start can
    # take tens of seconds; one call first keeps that start out of the timed call.
    asyncio.run(probe.run(command="true"))
    # fd 0 is a pipe that stays open with no data, as stdin is in a container run.
    read_end, write_end = os.pipe()
    saved_stdin = os.dup(0)
    os.dup2(read_end, 0)
    try:
        result = asyncio.run(probe.run(command="awk '{print}' | sort | tail -1; echo done"))
    finally:
        os.dup2(saved_stdin, 0)
        for fd in (saved_stdin, read_end, write_end):
            os.close(fd)
    assert "timed out" not in result.summary
    assert "done" in result.summary


@pytest.mark.skipif(not hasattr(os, "killpg") or shutil.which("bash") is None, reason="needs POSIX process groups")
def test_stop_running_ends_a_command_and_its_children(tmp_path):
    probe = ShellProbe(cwd=tmp_path, timeout=60.0)

    async def start_then_stop():
        command = asyncio.create_task(probe.run(command="sleep 30 | cat"))
        await asyncio.sleep(1.0)
        stopped = probe.stop_running()
        result = await asyncio.wait_for(command, timeout=10.0)
        return stopped, result

    stopped, result = asyncio.run(start_then_stop())
    assert stopped == 1
    assert "timed out" not in result.summary
    assert probe.stop_running() == 0


@pytest.mark.skipif(not os.path.exists("/proc/self/oom_score_adj") or shutil.which("bash") is None,
                    reason="needs Linux /proc")
def test_agent_command_is_first_to_end_on_low_memory(tmp_path):
    probe = ShellProbe(cwd=tmp_path, timeout=10.0)
    result = asyncio.run(probe.run(command="cat /proc/self/oom_score_adj"))
    assert "1000" in result.summary


def test_low_memory_wrapper_keeps_the_command():
    from sheldon.core.probes import OOM_SCORE_ADJ, first_to_end_on_low_memory

    argv = ["bash", "-lc", "echo hi"]
    wrapped = first_to_end_on_low_memory(argv)
    if os.path.exists(OOM_SCORE_ADJ):
        assert wrapped[-3:] == argv and wrapped[0] == "sh"
    else:
        assert wrapped == argv


def test_large_output_keeps_a_bounded_part_in_memory():
    import sys
    import tracemalloc

    from sheldon.core.probes import run_bounded

    argv = [sys.executable, "-c", "import sys; sys.stdout.write('a' * (30 * 2**20)); sys.stderr.write('err-end')"]
    tracemalloc.start()
    code, stdout, stderr, dropped = run_bounded(argv, cwd=None, env=None, timeout=60.0, keep_bytes=1000)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert code == 0
    assert stdout == "a" * 1000
    assert stderr == "err-end"
    assert dropped == 30 * 2**20 - 1000
    assert peak < 4 * 2**20


def test_small_output_is_kept_whole_with_universal_newlines():
    import sys

    from sheldon.core.probes import run_bounded

    argv = [sys.executable, "-c", r"import sys; sys.stdout.buffer.write(b'one\r\ntwo\rthree\n')"]
    code, stdout, stderr, dropped = run_bounded(argv, cwd=None, env=None, timeout=60.0, keep_bytes=1000)
    assert (code, stdout, stderr, dropped) == (0, "one\ntwo\nthree\n", "", 0)


def test_bounded_run_ends_at_the_timeout():
    import subprocess
    import sys
    import time

    from sheldon.core.probes import run_bounded

    running: set = set()
    start = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired):
        run_bounded([sys.executable, "-c", "import time; time.sleep(30)"], cwd=None, env=None,
                    timeout=1.0, keep_bytes=1000, running=running)
    assert time.monotonic() - start < 15.0
    assert not running


@pytest.mark.skipif(not hasattr(os, "killpg") or shutil.which("bash") is None, reason="needs POSIX process groups")
def test_short_command_does_not_wait_behind_many_long_ones(tmp_path):
    # More long commands than asyncio's default pool has threads (cpu count + 4, at most 32).
    long_count = min(32, (os.cpu_count() or 1) + 4) + 8
    probe = ShellProbe(cwd=tmp_path, timeout=60.0)

    async def go():
        long_runs = [asyncio.create_task(probe.run(command="sleep 6")) for _ in range(long_count)]
        await asyncio.sleep(0.5)
        loop = asyncio.get_running_loop()
        started = loop.time()
        short = await probe.run(command="echo short")
        waited = loop.time() - started
        await asyncio.gather(*long_runs)
        return short, waited

    short, waited = asyncio.run(go())
    assert "short" in short.summary
    assert waited < 3.0
