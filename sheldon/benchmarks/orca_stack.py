"""One telemetry stack per ORCA task, serving the task's own snapshot.

Upstream runs every trial in a container that materialises exactly one
Prometheus snapshot and restores the same-named OpenSearch snapshot, so the
agent sees telemetry up to the task's detection time and nothing after. A
single long-lived stack serving the whole six days to every task is a
different benchmark: on it an agent can read the flag turning off, the next
incident, and Friday's chaos from a Sunday-morning task.

This does what upstream's ``harbor-template/environment/entrypoint.sh`` does,
on the host, per task, under its own compose project:

    copy the task's Prometheus snapshot to a writable dir (Prometheus needs
        its data dir writable; the cache is read-only and shared)
    copy the task's restored OpenSearch data to a writable dir
    start opensearch, prometheus, jaeger, grafana from the template beside
        this module, each on an ephemeral host port
    wait until OpenSearch is healthy, the indices are there and Grafana answers

and tears it all down after the task is scored. Jaeger's ``max_span_age`` is
set from the age of the data, the way upstream's ``set_max_span_age.sh`` does,
because the snapshot is months old and the shipped 90-day lookback would
show an empty service list.

The restore is a step of its own (``RestoredData``, ``Stacks.restore``).
Upstream restores inside the service the agent talks to, with the whole
six-day snapshot repository mounted there, and that service will restore any
later snapshot for whoever asks. Here a snapshot is restored once, by an
OpenSearch no agent is given -- the ``-consolidated`` snapshot where it
exists, which is what upstream restores, else the plain one, which holds the
same indices -- and the resulting data directory is kept. Every task on that
snapshot starts from a copy of it, with no repository mounted.

Stacks are heavy -- about 4 GB each, OpenSearch's heap and page cache being
most of it -- so ``max_stacks`` bounds how many are up at once and tasks wait
their turn in ``up()``. That wait is awaited, not blocking, which is why the
runner calls this from ``Benchmark.prepare`` rather than from ``probes``.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
import shutil
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from sheldon.core.io import opaque_name

logger = logging.getLogger(__name__)

HERE = Path(__file__).resolve().parent / "orca_stack"
#: Any image with a shell that is already present for the stack itself.
CLEANUP_IMAGE = os.environ.get("ORCA_CLEANUP_IMAGE", "quay.io/prometheus/prometheus:v3.8.1")
#: The day the snapshot data was captured, for Jaeger's lookback. Upstream's
#: entrypoint defaults SNAPSHOT_DATA_DATE to this.
SNAPSHOT_DATA_DATE = date(2026, 4, 18)
MAX_SPAN_AGE_MARGIN_DAYS = 7
#: The name the snapshot repository is registered under for a restore.
REPOSITORY = "scheduled_backups"


@dataclass(frozen=True)
class Stack:
    task_id: str
    project: str
    workdir: Path
    grafana_url: str
    snapshot: str
    restored: str
    #: The other three, as upstream exports them into the agent's shells.
    prometheus_url: str = ""
    opensearch_url: str = ""
    jaeger_url: str = ""

    def env(self) -> dict[str, str]:
        """What upstream's /tmp/env-ports exports, addressed for this host."""
        return {"GRAFANA_URL": self.grafana_url, "JAEGER_URL": self.jaeger_url,
                "OPENSEARCH_URL": self.opensearch_url, "PROMETHEUS_URL": self.prometheus_url}


class RestoredData:
    """Restored OpenSearch data directories, one per snapshot.

    ``<root>/<snapshot>/data`` is the data directory an OpenSearch produced by
    restoring that snapshot and shutting down cleanly, and ``.ready`` beside
    it names what was restored. An entry is written once, before any task
    uses the snapshot, and only ever copied from: nothing a task's stack does
    to its own copy comes back here.
    """

    def __init__(self, root: Path) -> None:
        self.root = Path(root).expanduser().resolve()
        self._locks: dict[str, asyncio.Lock] = {}

    def lock(self, snapshot: str) -> asyncio.Lock:
        """Held while a snapshot is restored, so two tasks on one snapshot in
        this process make one restore."""
        return self._locks.setdefault(snapshot.lower(), asyncio.Lock())

    def entry(self, snapshot: str) -> Path:
        return self.root / snapshot.lower()

    def restored(self, snapshot: str) -> str | None:
        """The name restored into this snapshot's entry, or None without one."""
        marker = self.entry(snapshot) / ".ready"
        if not marker.exists():
            return None
        return marker.read_text(encoding="utf-8").strip()

    async def take(self, snapshot: str, os_data: Path) -> str:
        """Copy the entry's data directory into `os_data`; the name restored."""
        restored = self.restored(snapshot)
        if restored is None:
            raise RuntimeError(f"snapshot {snapshot} has not been restored into {self.root}")
        await _run("cp", "-a", f"{self.entry(snapshot) / 'data'}/.", str(os_data), timeout=1800)
        return restored

    def staging(self, snapshot: str) -> Path:
        """A fresh directory beside the entries to build one in."""
        self.root.mkdir(parents=True, exist_ok=True)
        tmp = self.root / f".{snapshot.lower()}.{os.getpid()}.{os.urandom(4).hex()}"
        tmp.mkdir()
        return tmp

    def publish(self, snapshot: str, restored: str, staging: Path) -> bool:
        """Make `staging` (holding `data/`) the entry for `snapshot`. Renamed
        into place, so a reader never sees a half-written entry; False when
        another process got there first, and the caller discards its own."""
        (staging / ".ready").write_text(restored, encoding="utf-8")
        try:
            staging.rename(self.entry(snapshot))
        except OSError:
            return False
        return True


class Stacks:
    """The stacks that are up, keyed by task id, and the cap on how many."""

    def __init__(self, *, snapshot_cache: Path, workroot: Path, restored: Path,
                 max_stacks: int = 3, max_restores: int = 2,
                 project_prefix: str = "orca") -> None:
        # Absolute, because compose reads a relative bind source that does not
        # start with ./ as the name of a volume and refuses the project.
        self.snapshot_cache = Path(snapshot_cache).expanduser().resolve()  # upstream's staged /app
        self.workroot = Path(workroot).expanduser().resolve()
        self.store = RestoredData(restored)
        self.sem = asyncio.Semaphore(max(1, int(max_stacks)))
        self.restore_sem = asyncio.Semaphore(max(1, int(max_restores)))
        # Two runs on one machine keep their stacks apart by giving each its
        # own workroot; the project name carries it so they cannot collide.
        self.prefix = f"{project_prefix}-{hashlib.sha256(str(self.workroot).encode()).hexdigest()[:8]}"
        self.live: dict[str, Stack] = {}
        self._lock = asyncio.Lock()

    # -- naming -----------------------------------------------------------

    def project_for(self, task_id: str) -> str:
        """The compose project of a task's stack. The task's opaque name, not
        its id: an ORCA id names the injected fault."""
        return f"{self.prefix}-{opaque_name(task_id)}"

    def workdir_for(self, task_id: str) -> Path:
        return self.workroot / opaque_name(task_id)

    # -- lifecycle --------------------------------------------------------

    async def up(self, task_id: str, snapshot: str) -> Stack:
        """Bring the task's stack up, waiting for a slot. Idempotent per task."""
        if task_id in self.live:
            return self.live[task_id]
        await self.sem.acquire()
        try:
            stack = await self._start(task_id, snapshot)
        except BaseException:
            self.sem.release()
            await self._destroy(self.project_for(task_id), self.workdir_for(task_id))
            raise
        async with self._lock:
            self.live[task_id] = stack
        return stack

    async def down(self, task_id: str) -> None:
        stack = self.live.pop(task_id, None)
        if stack is None:
            return
        try:
            await self._destroy(stack.project, stack.workdir)
        finally:
            self.sem.release()

    async def down_all(self) -> None:
        for tid in list(self.live):
            await self.down(tid)

    # -- the restore ------------------------------------------------------

    async def restore(self, snapshot: str) -> str:
        """Make sure `snapshot` is in the restored-data store; the name restored.

        The restore runs in an OpenSearch of its own, the only one that has
        the snapshot repository, which is stopped before its data directory is
        kept. No agent is running against it at any point.
        """
        async with self.store.lock(snapshot):
            done = self.store.restored(snapshot)
            if done is not None:
                return done
            async with self.restore_sem:
                return await self._restore_pass(snapshot)

    async def _restore_pass(self, snapshot: str) -> str:
        os_repo = self.snapshot_cache / "data" / "opensearch-repo-snapshots"
        if not os_repo.is_dir():
            raise FileNotFoundError(f"no OpenSearch snapshot repository at {os_repo}")
        name = snapshot.lower()
        project = f"{self.prefix}-restore-{hashlib.sha256(name.encode()).hexdigest()[:12]}"
        workdir = self.workroot / f"restore-{name}"
        await self._destroy(project, workdir)
        os_data = workdir / "opensearch-data"
        os_data.mkdir(parents=True, exist_ok=True)
        await _run("chmod", "-R", "a+rwX", str(os_data))
        env = self._compose_env(project, workdir, repository=os_repo)
        compose = self._compose(project)
        service = "opensearch-restore"
        logger.info("restoring snapshot %s into the restored-data store", snapshot)
        try:
            await _run(*compose, "--profile", "restore", "up", "-d", "--pull", "never", service,
                       env=env, timeout=600)
            await self._wait(lambda: self._os_health(compose, env, service), "opensearch health", 240)
            await _os(compose, env, "PUT", f"/_snapshot/{REPOSITORY}?verify=false",
                      {"type": "fs", "settings": {"location": "/usr/share/opensearch/snapshots",
                                                  "readonly": True}}, service=service)
            restored = await self._restore(compose, env, snapshot, service)
            await self._wait(lambda: self._os_indices(compose, env, service), "restored indices", 600)
            # The registration lives in the cluster state, which is in the data
            # directory: left there, every task's OpenSearch would start with a
            # repository pointing at a path it does not have.
            await _os(compose, env, "DELETE", f"/_snapshot/{REPOSITORY}", service=service)
            # Stopped cleanly, so the data directory is consistent to copy.
            await _run(*compose, "--profile", "restore", "stop", "-t", "60", service,
                       env=env, timeout=300)
            staging = self.store.staging(snapshot)
            # OpenSearch runs as its own uid and writes files the host user
            # cannot read; copy from a container, as root, and open them up.
            await _run("docker", "run", "--rm", "--user", "0",
                       "-v", f"{os_data}:/src:ro", "-v", f"{staging}:/dst",
                       "--entrypoint", "/bin/sh", CLEANUP_IMAGE, "-c",
                       "cp -a /src /dst/data && chmod -R a+rwX /dst/data", timeout=1800)
            if not self.store.publish(snapshot, restored, staging):
                await self._remove(staging)
            return self.store.restored(snapshot) or restored
        finally:
            await self._destroy(project, workdir)

    async def _restore(self, compose: list[str], env: dict[str, str], snapshot: str,
                       service: str) -> str:
        """Restore ``<name>-consolidated`` when the repository has it, else ``<name>``."""
        name = snapshot.lower()
        listing = await _os(compose, env, "GET", f"/_snapshot/{REPOSITORY}/{name}*", service=service)
        have = {s.get("snapshot") for s in (listing or {}).get("snapshots", [])}
        chosen = f"{name}-consolidated" if f"{name}-consolidated" in have else name
        if chosen not in have:
            raise RuntimeError(f"snapshot {name} is not in the OpenSearch repository")
        out = await _os(compose, env, "POST",
                        f"/_snapshot/{REPOSITORY}/{chosen}/_restore?wait_for_completion=true",
                        {"indices": "*", "include_global_state": False}, timeout=900,
                        service=service)
        snap = (out or {}).get("snapshot") or {}
        shards = snap.get("shards") or {}
        if shards and shards.get("failed"):
            raise RuntimeError(f"restore of {chosen} failed on {shards['failed']} shard(s)")
        return chosen

    # -- the work ---------------------------------------------------------

    def _compose(self, project: str) -> list[str]:
        return ["docker", "compose", "-p", project, "-f", str(HERE / "docker-compose.yml")]

    def _compose_env(self, project: str, workdir: Path, *,
                     repository: Path | None = None) -> dict[str, str]:
        env = {
            **os.environ,
            "COMPOSE_PROJECT_NAME": project,
            "STACK_CONFIG_DIR": str(HERE),
            "PROMETHEUS_DATA_DIR": str(workdir / "prometheus"),
            "OPENSEARCH_DATA_DIR": str(workdir / "opensearch-data"),
            "JAEGER_CONFIG": str(workdir / "jaeger-config.yml"),
        }
        if repository is not None:
            env["OPENSEARCH_SNAPSHOTS_DIR"] = str(repository)
        return env

    async def _start(self, task_id: str, snapshot: str) -> Stack:
        project = self.project_for(task_id)
        workdir = self.workdir_for(task_id)
        prom_src = self.snapshot_cache / "data" / "prometheus" / "snapshots" / snapshot
        if not prom_src.is_dir():
            raise FileNotFoundError(f"no Prometheus snapshot {snapshot} under {prom_src.parent}")
        await self.restore(snapshot)

        # A clean workdir every time: a stale data dir is another task's state.
        await self._destroy(project, workdir)
        prom_data = workdir / "prometheus"
        os_data = workdir / "opensearch-data"
        os_data.mkdir(parents=True, exist_ok=True)
        await _run("cp", "-a", str(prom_src), str(prom_data))
        restored = await self.store.take(snapshot, os_data)
        for d in (prom_data, os_data):
            await _run("chmod", "-R", "a+rwX", str(d))
        jaeger_cfg = workdir / "jaeger-config.yml"
        jaeger_cfg.write_text(_jaeger_config(max_span_age_hours()))

        env = self._compose_env(project, workdir)
        compose = self._compose(project)
        logger.info("[%s] starting stack %s from snapshot %s", task_id, project, snapshot)
        await _run(*compose, "up", "-d", "--pull", "never", "--remove-orphans", env=env, timeout=600)

        # OpenSearch healthy, then the indices, then Grafana.
        await self._wait(lambda: self._os_health(compose, env), "opensearch health", 240)
        await self._wait(lambda: self._os_indices(compose, env), "restored indices", 600)
        ports = {svc: await _compose_port(compose, env, svc, p)
                 for svc, p in (("grafana", 3000), ("prometheus", 9090), ("opensearch", 9200), ("jaeger", 16686))}
        grafana = f"http://127.0.0.1:{ports['grafana']}"
        await self._wait(lambda: _http_ok(f"{grafana}/api/health"), "grafana health", 180)
        logger.info("[%s] stack ready at %s (restored %s)", task_id, grafana, restored)
        return Stack(task_id=task_id, project=project, workdir=workdir,
                     grafana_url=grafana, snapshot=snapshot, restored=restored,
                     prometheus_url=f"http://127.0.0.1:{ports['prometheus']}",
                     opensearch_url=f"http://127.0.0.1:{ports['opensearch']}",
                     # jaeger_query serves under base_path /jaeger/ui, as upstream's does
                     jaeger_url=f"http://127.0.0.1:{ports['jaeger']}/jaeger/ui")

    async def _destroy(self, project: str, workdir: Path) -> None:
        env = self._compose_env(project, workdir)
        await _run(*self._compose(project), "--profile", "restore", "down", "-v", "--remove-orphans",
                   "-t", "15", env=env, timeout=300, check=False)
        await self._remove(workdir)

    @staticmethod
    async def _remove(path: Path) -> None:
        if not path.exists():
            return
        # Prometheus runs as nobody and OpenSearch as uid 1000, and both
        # create directories the host user cannot remove. Delete from a
        # container, as root, the way upstream's per-trial tree is cleaned.
        await _run("docker", "run", "--rm", "--user", "0", "-v", f"{path}:/w",
                   "--entrypoint", "/bin/sh", CLEANUP_IMAGE, "-c", "rm -rf /w/* /w/.[!.]* 2>/dev/null; true",
                   timeout=300, check=False)
        shutil.rmtree(path, ignore_errors=True)
        if path.exists():
            raise RuntimeError(f"could not remove {path}")

    # -- probes -----------------------------------------------------------

    async def _os_health(self, compose: list[str], env: dict[str, str],
                         service: str = "opensearch") -> bool:
        out = await _os(compose, env, "GET", "/_cluster/health", check=False, service=service)
        return bool(out) and out.get("status") in ("green", "yellow")

    async def _os_indices(self, compose: list[str], env: dict[str, str],
                          service: str = "opensearch") -> bool:
        out = await _os(compose, env, "GET", "/_cat/indices?format=json", check=False, service=service)
        return isinstance(out, list) and any(str(i.get("index", "")).startswith(("otel-logs", "jaeger")) for i in out)

    @staticmethod
    async def _wait(probe, what: str, seconds: float) -> None:
        deadline = asyncio.get_event_loop().time() + seconds
        while True:
            try:
                if await probe():
                    return
            except Exception:  # noqa: BLE001, S110 - a probe that errors is not ready yet
                pass
            if asyncio.get_event_loop().time() > deadline:
                raise TimeoutError(f"gave up waiting for {what} after {seconds:.0f}s")
            await asyncio.sleep(3)


# -- helpers ------------------------------------------------------------------

def max_span_age_hours(today: date | None = None) -> int:
    """Jaeger lookback covering the snapshot's age plus a margin, in hours."""
    age = ((today or datetime.now(UTC).date()) - SNAPSHOT_DATA_DATE).days
    return max(0, age + MAX_SPAN_AGE_MARGIN_DAYS) * 24


def _jaeger_config(hours: int) -> str:
    text = (HERE / "jaeger-config-snapshot.yml").read_text(encoding="utf-8")
    return re.sub(r"max_span_age:\s*\S+", f"max_span_age: {hours}h", text)


async def _run(*argv: str, env: dict[str, str] | None = None, timeout: float = 120,
               check: bool = True, cwd: str | None = None) -> str:
    proc = await asyncio.create_subprocess_exec(
        *argv, env=env, cwd=cwd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except TimeoutError:
        try:
            proc.kill()
        except ProcessLookupError:  # exited as the timeout fired
            pass
        raise TimeoutError(
            f"{argv[0]} {argv[1] if len(argv) > 1 else ''} timed out after {timeout}s") from None
    text = out.decode(errors="replace")
    if check and proc.returncode != 0:
        raise RuntimeError(f"{' '.join(argv[:4])}... exited {proc.returncode}: {text[-800:]}")
    return text


async def _os(compose: list[str], env: dict[str, str], method: str, path: str,
              body: dict[str, Any] | None = None, *, timeout: float = 120, check: bool = True,
              service: str = "opensearch") -> Any:
    """An OpenSearch API call from inside the project, through curl in the
    container, so it works for a service that is not published on the host."""
    argv = [*compose, "exec", "-T", service, "curl", "-s", "-X", method,
            f"http://localhost:9200{path}", "-H", "Content-Type: application/json"]
    if body is not None:
        argv += ["-d", json.dumps(body)]
    text = await _run(*argv, env=env, timeout=timeout, check=check)
    try:
        return json.loads(text) if text.strip() else None
    except json.JSONDecodeError:
        return None


async def _compose_port(compose: list[str], env: dict[str, str], service: str, port: int) -> int:
    text = await _run(*compose, "port", service, str(port), env=env)
    m = re.search(r":(\d+)\s*$", text.strip())
    if not m:
        raise RuntimeError(f"could not read the host port of {service}:{port}: {text!r}")
    return int(m.group(1))


async def _http_ok(url: str) -> bool:
    text = await _run("curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", url, timeout=15, check=False)
    return text.strip() == "200"
