"""Stored outputs can also be kept as plain text with an index (`retrieval_text`); off by default."""

import asyncio
import json

from sheldon.core.probes import Probe, ProbeResult, ProbeSet, ShellProbe


class EchoProbe(Probe):
    name = "run_shell"
    description = "echo"
    input_schema = {"type": "object", "properties": {"command": {"type": "string"}}}

    async def run(self, **kwargs):
        return ProbeResult(summary='line "one"\nline\ttwo', ok=True)


def test_text_copy_and_index_when_on(tmp_path):
    tools = ProbeSet([EchoProbe()])
    tools.record_dir = tmp_path
    tools.record_text = True
    asyncio.run(tools.dispatch("run_shell", {"command": "cat a.txt\n| head"}))
    asyncio.run(tools.view().dispatch("run_shell", {"command": "ls"}))
    assert (tmp_path / "r1.txt").read_text(encoding="utf-8") == '# r1 run_shell ok\n$ cat a.txt\n| head\n\nline "one"\nline\ttwo\n'
    lines = (tmp_path / "index.tsv").read_text(encoding="utf-8").splitlines()
    assert lines == ["r1\trun_shell\tok\t19\tcat a.txt | head", "r2\trun_shell\tok\t19\tls"]
    assert json.loads((tmp_path / "r2.json").read_text(encoding="utf-8"))["id"] == "r2"


def test_json_only_by_default(tmp_path):
    tools = ProbeSet([EchoProbe()])
    tools.record_dir = tmp_path
    asyncio.run(tools.dispatch("run_shell", {"command": "ls"}))
    assert sorted(p.name for p in tmp_path.iterdir()) == ["r1.json"]


def test_shell_description_names_the_index_only_when_on(tmp_path):
    probe = ShellProbe(cwd=tmp_path, record_dir=tmp_path)
    assert "index.tsv" not in probe.description and "JSON" in probe.description
    probe.record_text = True
    assert "index.tsv" in probe.description and "rN.txt" in probe.description
