"""The per-task telemetry stacks: what they are named, and that a task's
OpenSearch is never given the snapshot repository."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
import yaml

from sheldon.benchmarks import orca_stack, orca_stack_apptainer
from sheldon.benchmarks.orca_stack import HERE, RestoredData, Stacks, max_span_age_hours
from sheldon.benchmarks.orca_stack_apptainer import ApptainerStacks, _Procs
from sheldon.core.io import opaque_name

TID = "d1-x1-cartfailure-on-00-hard_ttd60m_range30m_off+10m"


def test_stack_names_carry_the_opaque_name_never_the_task_id(tmp_path):
    for stacks in (
        Stacks(snapshot_cache=tmp_path, workroot=tmp_path / "w", restored=tmp_path / "r"),
        ApptainerStacks(
            snapshot_cache=tmp_path,
            workroot=tmp_path / "w",
            images_dir=tmp_path,
            restored=tmp_path / "r",
        ),
    ):
        project, workdir = stacks.project_for(TID), stacks.workdir_for(TID)
        assert workdir.name == opaque_name(TID) and project.endswith(opaque_name(TID))
        assert "cartfailure" not in project.lower() and "cartfailure" not in str(workdir).lower()


def test_two_workroots_give_two_compose_projects(tmp_path):
    a = Stacks(snapshot_cache=tmp_path, workroot=tmp_path / "a", restored=tmp_path / "r")
    b = Stacks(snapshot_cache=tmp_path, workroot=tmp_path / "b", restored=tmp_path / "r")
    assert a.project_for(TID) != b.project_for(TID)


def test_only_the_restore_service_is_given_the_snapshot_repository():
    services = yaml.safe_load((HERE / "docker-compose.yml").read_text())["services"]

    def has_repo(name: str) -> tuple[bool, bool]:
        svc = services[name]
        return (
            any("snapshots" in str(v) for v in svc.get("volumes", [])),
            any(str(e).startswith("path.repo=") for e in svc.get("environment", [])),
        )

    assert has_repo("opensearch") == (False, False)
    assert has_repo("opensearch-restore") == (True, True)
    assert services["opensearch-restore"]["profiles"] == ["restore"]
    assert "ports" not in services["opensearch-restore"]  # not published, not given to an agent
    # the four an agent is given are reachable from this machine only
    for name in ("opensearch", "prometheus", "jaeger", "grafana"):
        assert all(str(p).startswith("127.0.0.1::") for p in services[name]["ports"]), name
    assert set(services) == {"opensearch", "opensearch-restore", "prometheus", "jaeger", "grafana"}


async def test_the_apptainer_opensearch_has_the_repository_only_when_restoring(
    tmp_path, monkeypatch
):
    images = tmp_path / "images"
    (images / "opensearch-config" / "config").mkdir(parents=True)
    (images / "opensearch.sif").write_text("")
    stacks = ApptainerStacks(
        snapshot_cache=tmp_path, workroot=tmp_path / "w", images_dir=images, restored=tmp_path / "r"
    )
    seen: list[list[str]] = []

    async def spawn(procs, name, logs, argv, env):
        seen.append(argv)

    monkeypatch.setattr(stacks, "_spawn", spawn)
    ports = stacks._ports(0)
    await stacks._spawn_opensearch(_Procs(), tmp_path / "task", ports)
    await stacks._spawn_opensearch(
        _Procs(), tmp_path / "restore", ports, repository=tmp_path / "repo"
    )
    task, restore = (" ".join(a) for a in seen)
    assert "path.repo" not in task and "snapshots" not in task
    assert "-Epath.repo=/usr/share/opensearch/snapshots" in restore
    assert f"{tmp_path / 'repo'}:/usr/share/opensearch/snapshots:ro" in restore
    assert f"-Ehttp.port={ports['opensearch']}" in task


async def test_restored_data_is_published_once_and_only_copied_from(tmp_path):
    store = RestoredData(tmp_path / "restored")
    assert store.restored("SNAP-A") is None
    with pytest.raises(RuntimeError, match="has not been restored"):
        await store.take("SNAP-A", tmp_path / "x")
    staging = store.staging("SNAP-A")
    (staging / "data").mkdir()
    (staging / "data" / "segment").write_text("restored")
    assert store.publish("SNAP-A", "snap-a-consolidated", staging) is True
    assert store.restored("snap-a") == "snap-a-consolidated"  # keyed without case
    late = store.staging("SNAP-A")
    (late / "data").mkdir()
    assert store.publish("SNAP-A", "other", late) is False  # the first one stands
    assert store.restored("SNAP-A") == "snap-a-consolidated"
    copy = tmp_path / "task" / "opensearch-data"
    copy.mkdir(parents=True)
    assert await store.take("SNAP-A", copy) == "snap-a-consolidated"
    (copy / "segment").write_text("changed by the task")
    assert (store.entry("SNAP-A") / "data" / "segment").read_text() == "restored"
    assert store.lock("SNAP-A") is store.lock("snap-a")


async def test_a_stack_will_not_start_on_a_snapshot_that_is_not_there(tmp_path):
    stacks = Stacks(snapshot_cache=tmp_path, workroot=tmp_path / "w", restored=tmp_path / "r")
    with pytest.raises(FileNotFoundError, match="Prometheus snapshot"):
        await stacks._start(TID, "20260419T215712Z-abc")


def test_grafana_and_jaeger_are_pointed_at_the_stacks_own_ports(tmp_path):
    d = tmp_path / "datasources"
    d.mkdir()
    (d / "default.yaml").write_text("url: http://prometheus:9090\n")
    (d / "opensearch.yaml").write_text("url: http://opensearch:9200/\n")
    ports = {
        "prometheus": 31001,
        "jaeger": 31004,
        "opensearch": 31002,
        "jaeger_health": 31007,
        "jaeger_query_grpc": 31008,
    }
    orca_stack_apptainer._rewrite_datasources(d, ports)
    assert (d / "default.yaml").read_text() == "url: http://127.0.0.1:31001\n"
    assert (d / "opensearch.yaml").read_text() == "url: http://127.0.0.1:31002/\n"
    config = orca_stack_apptainer._jaeger_config_for(ports, 5000)
    assert "max_span_age: 5000h" in config and "endpoint: 127.0.0.1:31004" in config


def test_jaegers_lookback_covers_the_age_of_the_data():
    captured = orca_stack.SNAPSHOT_DATA_DATE
    assert max_span_age_hours(captured) == 7 * 24
    assert max_span_age_hours(date(captured.year + 1, captured.month, captured.day)) > 365 * 24
    assert isinstance(Path(HERE / "jaeger-config-snapshot.yml").read_text(), str)


def test_a_tasks_grafana_is_started_with_no_way_out_of_the_machine():
    env = orca_stack_apptainer._grafana_env({"grafana": 27600})
    assert env["GF_SERVER_HTTP_PORT"] == "27600"
    assert env["HTTP_PROXY"] == env["HTTPS_PROXY"] == "http://127.0.0.1:9"
    assert "NO_PROXY" not in env and "GF_INSTALL_PLUGINS" not in env


def test_a_stack_is_refused_when_grafanas_plugin_is_not_staged(tmp_path):
    images = tmp_path / "images"
    (images / "opensearch-config" / "config").mkdir(parents=True)
    for svc in orca_stack_apptainer.SERVICES:
        (images / f"{svc}.sif").write_text("")
    stacks = ApptainerStacks(
        snapshot_cache=tmp_path, workroot=tmp_path / "w", images_dir=images, restored=tmp_path / "r"
    )
    with pytest.raises(FileNotFoundError, match="grafana-opensearch-datasource"):
        stacks._check_images()
    (images / "grafana-plugins" / "grafana-opensearch-datasource").mkdir(parents=True)
    stacks._check_images()
