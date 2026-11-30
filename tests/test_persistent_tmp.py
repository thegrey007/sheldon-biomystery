"""`persistent_tmp`: the sandbox's `/tmp` is the working directory's `.tmp` folder, kept between commands."""

import shutil

import pytest

from sheldon.benchmarks.biomystery import BioMysteryBench
from sheldon.core import isolation
from sheldon.core.isolation import Sandbox
from sheldon.core.types import Task


@pytest.fixture
def fake_bwrap(monkeypatch):
    real_which = shutil.which
    monkeypatch.setattr(isolation.shutil, "which",
                        lambda name: "/usr/bin/bwrap" if name == "bwrap" else real_which(name))


def test_default_tmp_is_a_fresh_tmpfs(fake_bwrap, tmp_path):
    argv = Sandbox.of().wrap(["true"], chdir=tmp_path)
    i = argv.index("--tmpfs")
    assert argv[i + 1] == "/tmp" and not (tmp_path / ".tmp").exists()


def test_persistent_tmp_binds_the_working_directory_tmp_folder(fake_bwrap, tmp_path):
    argv = Sandbox.of(persistent_tmp=True).wrap(["true"], chdir=tmp_path)
    kept = str(tmp_path / ".tmp")
    i = argv.index(kept)
    assert argv[i - 1] == "--bind" and argv[i + 1] == "/tmp" and "--tmpfs" not in argv
    assert (tmp_path / ".tmp").is_dir()
    assert argv.index(kept) < argv.index("--chdir")


def test_merged_keeps_persistent_tmp():
    assert Sandbox.of().merged(Sandbox.of(persistent_tmp=True)).persistent_tmp
    assert Sandbox.of(persistent_tmp=True).merged(Sandbox.of()).persistent_tmp


def test_biomystery_option_sets_persistent_tmp(monkeypatch):
    monkeypatch.setattr(isolation, "available", lambda: True)
    task = Task(id="t", benchmark="biomysterybench", question="Which sample?", answer=None)
    assert BioMysteryBench(root=".", isolate=True, persistent_tmp=True).sandbox(task).persistent_tmp
    assert not BioMysteryBench(root=".", isolate=True).sandbox(task).persistent_tmp
