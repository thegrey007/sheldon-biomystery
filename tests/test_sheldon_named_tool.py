"""The SHELDON options `named_tool_rule` and `workspace_file_list`."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
import sheldon_prompt_fixture as fx

from sheldon.methods.sheldon import stages
from sheldon.methods.sheldon.workspace_files import MAX_LINES, MIN_SIZE_BYTES, list_workspace_files

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "sheldon_default_prompts.json").read_text(encoding="utf-8"))

RULE_START = "If the task names a tool or package, install it and run it before you write an approximation of it."
SECTION_TITLE = "Files that earlier sessions of this run left in the shared workspace"
RULE_STAGES = {"candidate_analysis", "comparative_analysis", "session_comparative_analysis"}


def make_file(path: Path, size_bytes: int, mtime: float | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size_bytes)
    if mtime is not None:
        os.utime(path, (mtime, mtime))


def run_in(workspace: Path, **params):
    """A run whose workspace is `workspace`, configured (and so snapshotted) as the method does."""
    run = fx.build_run(**params)
    run.ctx.tools.probes["query_counts"].cwd = str(workspace)
    fx.configure(run)
    return run


def texts(prompts: dict[str, dict[str, str]]) -> dict[str, str]:
    return {name: "\n".join(prompt.values()) for name, prompt in prompts.items()}


# -- the defaults change nothing --------------------------------------------------


@pytest.mark.parametrize("params", [{}, {"named_tool_rule": False, "workspace_file_list": False}])
def test_default_parameters_render_every_stage_prompt_as_before(params, tmp_path):
    make_file(tmp_path / "result.tsv", 5000)
    run = run_in(tmp_path, **params)
    prompts = fx.stage_prompts(run)
    assert prompts.keys() == FIXTURE["prompts"].keys()
    for name, expected in FIXTURE["prompts"].items():
        assert prompts[name] == expected, name


@pytest.mark.parametrize("name", ["named_tool_rule", "workspace_file_list"])
def test_a_value_that_is_not_true_or_false_raises(name):
    run = fx.build_run(**{name: "yes"})
    with pytest.raises(ValueError, match=name):
        fx.configure(run)


# -- named_tool_rule -------------------------------------------------------------


def test_named_tool_rule_is_in_the_candidate_and_comparative_prompts_only(tmp_path):
    run = run_in(tmp_path, named_tool_rule=True)
    shown = texts(fx.stage_prompts(run))
    assert {name for name, text in shown.items() if RULE_START in text} == RULE_STAGES
    for name in RULE_STAGES:
        assert stages.NAMED_TOOL_RULE in shown[name]
    assert "micromamba create -y -p $SHELDON_WORKSPACE/envs/<tool> -c bioconda -c conda-forge <tool>" in shown[
        "candidate_analysis"]


def test_named_tool_rule_changes_no_other_text(tmp_path):
    run = run_in(tmp_path, named_tool_rule=True)
    for name, prompt in fx.stage_prompts(run).items():
        for part, text in prompt.items():
            expected = FIXTURE["prompts"][name][part]
            if name in RULE_STAGES and RULE_START in text:
                assert text.replace(f"- {stages.NAMED_TOOL_RULE}\n", "") == expected, name
            else:
                assert text == expected, name


# -- workspace_file_list ---------------------------------------------------------


def test_workspace_list_is_in_the_candidate_and_comparative_prompts_only(tmp_path):
    run = run_in(tmp_path, workspace_file_list=True)
    make_file(tmp_path / "work_h1" / "counts.tsv", 4096)
    shown = texts(fx.stage_prompts(run))
    assert {name for name, text in shown.items() if SECTION_TITLE in text} == RULE_STAGES
    for name in RULE_STAGES:
        assert "- work_h1/counts.tsv (4.0 KB)" in shown[name]


def test_workspace_list_is_made_fresh_for_each_prompt(tmp_path):
    run = run_in(tmp_path, workspace_file_list=True)
    assert "(none)" in fx.prompt_of(fx.local_step(run))["user"]
    make_file(tmp_path / "late.tsv", 2048)
    assert "- late.tsv (2.0 KB)" in fx.prompt_of(fx.local_step(run))["user"]


def test_workspace_list_gives_none_for_an_empty_or_missing_workspace(tmp_path):
    assert list_workspace_files(str(tmp_path)) == "(none)"
    assert list_workspace_files(str(tmp_path / "missing")) == "(none)"
    assert list_workspace_files("") == "(none)"
    run = run_in(tmp_path, workspace_file_list=True)
    assert f"**{SECTION_TITLE}**\n\n(none)" in fx.prompt_of(fx.local_step(run))["user"]


def test_workspace_list_applies_the_size_floor(tmp_path):
    make_file(tmp_path / "small.txt", MIN_SIZE_BYTES - 1)
    make_file(tmp_path / "exact.txt", MIN_SIZE_BYTES)
    assert list_workspace_files(str(tmp_path)) == "- exact.txt (1.0 KB)"


def test_workspace_list_skips_hidden_files_and_folders(tmp_path):
    make_file(tmp_path / ".hidden.txt", 5000)
    make_file(tmp_path / ".home" / "cache.bin", 5000)
    make_file(tmp_path / "work_h1" / ".state", 5000)
    make_file(tmp_path / "work_h1" / "seen.txt", 5000)
    assert list_workspace_files(str(tmp_path)) == "- work_h1/seen.txt (4.9 KB)"


def test_workspace_list_folds_each_environment_into_one_line(tmp_path):
    make_file(tmp_path / "envs" / "crispresso2" / "bin" / "CRISPResso", 90_000)
    make_file(tmp_path / "envs" / "crispresso2" / "lib" / "big.so", 90_000)
    make_file(tmp_path / "envs" / "samtools" / "bin" / "samtools", 90_000)
    make_file(tmp_path / "envs" / "loose.txt", 90_000)
    make_file(tmp_path / "out.tsv", 3000, mtime=1)
    os.utime(tmp_path / "envs" / "crispresso2", (3, 3))
    os.utime(tmp_path / "envs" / "samtools", (2, 2))
    assert list_workspace_files(str(tmp_path)).splitlines()[:3] == [
        "- envs/crispresso2/ (environment)", "- envs/samtools/ (environment)", "- out.tsv (2.9 KB)"]
    assert "CRISPResso (" not in list_workspace_files(str(tmp_path))


def test_workspace_list_is_newest_first_and_capped(tmp_path):
    for i in range(MAX_LINES + 10):
        make_file(tmp_path / f"file_{i:03d}.txt", 2000, mtime=1000 + i)
    lines = list_workspace_files(str(tmp_path)).splitlines()
    assert len(lines) == MAX_LINES == 40
    assert lines[0] == f"- file_{MAX_LINES + 9:03d}.txt (2.0 KB)"
    assert lines[-1] == "- file_010.txt (2.0 KB)"


def test_workspace_list_shows_sizes_in_kilobytes_and_megabytes(tmp_path):
    make_file(tmp_path / "a" / "big.bin", 3 * 1024 * 1024, mtime=2)
    make_file(tmp_path / "a" / "mid.bin", 1536, mtime=1)
    assert list_workspace_files(str(tmp_path)).splitlines() == ["- a/big.bin (3.0 MB)", "- a/mid.bin (1.5 KB)"]


# -- the snapshot: files that were already there are not "left by earlier sessions" ---------


def listed(run) -> str:
    return fx.prompt_of(fx.local_step(run))["user"]


def test_a_file_present_at_the_snapshot_is_left_out(tmp_path):
    make_file(tmp_path / "data.csv", 5000)
    run = run_in(tmp_path, workspace_file_list=True)
    assert run.workspace_snapshot["data.csv"][0] == 5000
    assert "data.csv" not in listed(run)
    assert f"**{SECTION_TITLE}**\n\n(none)" in listed(run)


def test_a_file_present_at_the_snapshot_appears_after_a_change(tmp_path):
    make_file(tmp_path / "data.csv", 5000, mtime=1000)
    make_file(tmp_path / "other.csv", 5000, mtime=1000)
    run = run_in(tmp_path, workspace_file_list=True)
    make_file(tmp_path / "data.csv", 6000, mtime=1000)
    shown = listed(run)
    assert "- data.csv (5.9 KB)" in shown
    assert "other.csv" not in shown
    make_file(tmp_path / "other.csv", 5000, mtime=2000)
    assert "- other.csv (4.9 KB)" in listed(run)


def test_a_file_made_after_the_snapshot_appears(tmp_path):
    make_file(tmp_path / "data.csv", 5000)
    run = run_in(tmp_path, workspace_file_list=True)
    make_file(tmp_path / "work_h1" / "counts.tsv", 4096)
    shown = listed(run)
    assert "- work_h1/counts.tsv (4.0 KB)" in shown
    assert "data.csv" not in shown


def test_the_snapshot_is_taken_once_and_not_again_at_a_later_list(tmp_path):
    run = run_in(tmp_path, workspace_file_list=True)
    make_file(tmp_path / "late.tsv", 3000)
    listed(run)
    listed(run)
    assert "late.tsv" not in run.workspace_snapshot


def test_a_list_before_any_snapshot_takes_it_first(tmp_path):
    make_file(tmp_path / "data.csv", 5000)
    run = fx.build_run(workspace_file_list=True)
    run.ctx.tools.probes["query_counts"].cwd = str(tmp_path)
    assert run.workspace_snapshot is None
    assert "data.csv" not in listed(run)
    assert "data.csv" in run.workspace_snapshot
