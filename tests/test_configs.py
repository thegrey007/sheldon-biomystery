"""The shipped configs: each loads, and each says what it runs with."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from sheldon.core.config import Config
from sheldon.engines import get as get_engine

CONFIGS = Path(__file__).resolve().parents[1] / "configs"
ALL = sorted(
    [CONFIGS / "default.yaml", CONFIGS / "pilot.yaml", *(CONFIGS / "experiments").glob("*.yaml")]
)
EXPERIMENTS = CONFIGS / "experiments"


def load(name: str) -> Config:
    return Config.load(EXPERIMENTS / name)


def ids(cfg: Config) -> list[str]:
    return [t.strip() for t in cfg.tasks.split(",") if t.strip()]


@pytest.mark.parametrize("path", ALL, ids=lambda p: p.name)
def test_every_config_loads_and_states_its_settings(path):
    cfg = Config.load(path)
    text = path.read_text()
    assert cfg.effort == "default" and re.search(r"^effort: default", text, re.M)
    assert cfg.params.get("web_tools") is False
    if path.parent == EXPERIMENTS:
        assert re.search(r"^  network_jail: (true|false)", text, re.M)
    if cfg.method == "sheldon":
        assert re.search(r"^  finalize: (ranked|evidence)", text, re.M)
    get_engine(cfg.engine, **{"reasoning": cfg.effort, **(cfg.params.get("engine_params") or {})})


def test_the_jail_is_on_exactly_where_a_benchmark_has_one():
    for path in EXPERIMENTS.glob("*.yaml"):
        cfg = Config.load(path)
        assert cfg.params["network_jail"] is (cfg.benchmark in ("orca-bench", "med-dx")), path.name


def test_the_orca_paper_setting():
    codex, sheldon = load("095_orca_published_codex.yaml"), load("096_orca_published_sheldon.yaml")
    assert len(ids(codex)) == len(set(ids(codex))) == 30 and ids(sheldon) == ids(codex)
    opts = codex.params["benchmark_opts"]
    assert sheldon.params["benchmark_opts"] == opts
    assert (codex.split, opts["interface"], opts["gold_window"]) == (
        "published",
        "upstream",
        "stated",
    )
    assert opts["per_task_stack"] is True and opts["fake_clock"] is True
    assert (codex.method, codex.engine, codex.max_usd, codex.max_seconds) == (
        "direct",
        "codex",
        None,
        3600,
    )
    assert (sheldon.method, sheldon.engine, sheldon.max_rounds, sheldon.max_usd) == (
        "sheldon",
        "toolloop",
        4,
        5.0,
    )
    assert (
        sheldon.params["finalize"] == "ranked"
        and sheldon.params["candidate_analysis_engine"] == "codex"
    )
    assert sheldon.params["max_regions"] == 10
    template = Path(__file__).resolve().parents[1] / opts["instruction_template"]
    assert template.is_file()


def test_the_diagnosis_arena_paper_setting():
    codex, sheldon = load("097_med_dx_codex.yaml"), load("098_med_dx_sheldon.yaml")
    assert len(ids(codex)) == len(set(ids(codex))) == 50 and ids(sheldon) == ids(codex)
    assert codex.params["benchmark_opts"]["narrative"] == "chief_complaint"
    assert sheldon.params["benchmark_opts"] == codex.params["benchmark_opts"]
    assert (sheldon.method, sheldon.engine, sheldon.max_rounds, sheldon.max_usd) == (
        "sheldon",
        "toolloop",
        4,
        5.0,
    )
    assert sheldon.params["finalize"] == "evidence"
    assert sheldon.params["max_regions"] == 10
    assert sheldon.params["candidate_analysis_engine_params"]["serve_probes"] is True


@pytest.mark.parametrize(
    ("arm", "switch", "value"),
    [
        ("no_comparative_analysis", "comparative_analysis", False),
        ("no_observation_space", "observation_memory", "round"),
        ("no_continued_exploration", "explore_new", "first_round"),
        ("explore_without_tools", "explore_looks", False),
    ],
)
@pytest.mark.parametrize(
    ("bench", "full"),
    [("orca", "096_orca_published_sheldon.yaml"), ("med_dx", "098_med_dx_sheldon.yaml")],
)
def test_an_ablation_config_differs_from_the_full_method_in_one_switch(
    bench, full, arm, switch, value
):
    base = load(full)
    path = next(EXPERIMENTS.glob(f"*_{bench}_ablation_{arm}.yaml"))
    cfg = Config.load(path)
    changed = {k: v for k, v in cfg.params.items() if base.params.get(k) != v}
    assert changed == {switch: value}
    for field in (
        "benchmark",
        "split",
        "method",
        "engine",
        "tasks",
        "model",
        "effort",
        "max_rounds",
        "max_usd",
        "max_seconds",
    ):
        assert getattr(cfg, field) == getattr(base, field)
    assert cfg.config_hash != base.config_hash


@pytest.mark.parametrize(
    ("rlm", "base"),
    [
        ("105_orca_published_rlm.yaml", "095_orca_published_codex.yaml"),
        ("106_med_dx_rlm.yaml", "097_med_dx_codex.yaml"),
    ],
)
def test_the_rlm_arms_are_the_codex_arms_on_another_engine(rlm, base):
    r, b = load(rlm), load(base)
    assert (r.method, r.engine) == ("direct", "rlm_tools")
    assert ids(r) == ids(b) and r.params["benchmark_opts"] == b.params["benchmark_opts"]
    assert (r.max_usd, r.max_seconds, r.model, r.effort) == (5.0, 3600, b.model, b.effort)
    assert r.params["network_jail"] is True and r.params["web_tools"] is False
    ep = r.params["engine_params"]
    assert (ep["max_iterations"], ep["max_depth"], ep["max_concurrent_subcalls"]) == (30, 1, 4)
    assert ep["system_note"] == "mechanism"


@pytest.mark.parametrize(
    ("react", "base"),
    [
        ("107_orca_published_react.yaml", "095_orca_published_codex.yaml"),
        ("108_med_dx_react.yaml", "097_med_dx_codex.yaml"),
    ],
)
def test_the_react_arms_are_the_codex_arms_on_the_tool_loop(react, base):
    r, b = load(react), load(base)
    assert (r.method, r.engine) == ("direct", "toolloop")
    assert ids(r) == ids(b) and r.params["benchmark_opts"] == b.params["benchmark_opts"]
    assert (r.max_usd, r.max_seconds, r.model, r.effort) == (5.0, 3600, b.model, b.effort)
    assert r.params["network_jail"] is True and r.params["web_tools"] is False
    assert r.params["engine_params"]["max_steps"] == 60


@pytest.mark.parametrize(
    ("bench", "full"),
    [("orca", "096_orca_published_sheldon.yaml"), ("med_dx", "098_med_dx_sheldon.yaml")],
)
def test_the_combined_arm_adds_no_observation_space_to_explore_without_tools(bench, full):
    base = load(full)
    single = Config.load(next(EXPERIMENTS.glob(f"*_{bench}_ablation_explore_without_tools.yaml")))
    both = Config.load(
        next(
            EXPERIMENTS.glob(f"*_{bench}_ablation_explore_without_tools_attached_observations.yaml")
        )
    )
    changed = {k: v for k, v in both.params.items() if base.params.get(k) != v}
    assert changed == {
        "explore_looks": False,
        "observations": "attached",
        "observation_regions": False,
    }
    assert {k: v for k, v in both.params.items() if single.params.get(k) != v} == {
        "observations": "attached",
        "observation_regions": False,
    }
    for field in (
        "benchmark",
        "split",
        "method",
        "engine",
        "tasks",
        "model",
        "effort",
        "max_rounds",
        "max_usd",
    ):
        assert getattr(both, field) == getattr(base, field)
