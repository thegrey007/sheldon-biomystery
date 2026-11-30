"""The per-task ORCA telemetry stack on a host without Docker: apptainer.

Same contract as `orca_stack.Stacks` -- `up(task_id, snapshot)` returns a
`Stack` with the four URLs, `down(task_id)` tears it down, `max_stacks`
bounds how many are up, `restore(snapshot)` fills the restored-data store --
and the same work per task: copy the Prometheus snapshot and the snapshot's
restored OpenSearch data to writable dirs, start OpenSearch, Prometheus,
Jaeger and Grafana, wait for the indices and for Grafana. As there, the
snapshot repository is mounted only into the OpenSearch that does the
restore, never into a task's.

What differs is only how the four processes are run. There is no daemon,
no compose project and no private network: each service is one
`apptainer exec` child of this process, on the host's network, listening on
127.0.0.1 at a port chosen for this task. Grafana's datasources, Jaeger's
storage and Prometheus's listener are written per task to say so, where the
compose file could rely on `http://prometheus:9090`. That is closer to
upstream than the compose stack is -- upstream runs all four inside one
container and they reach each other over localhost too.

Images are SIF files built once from the same images the compose file
pins (`orca_stack/docker-compose.yml`); `images_dir` names them, beside a
copy of OpenSearch's `config/` tree and Grafana's OpenSearch plugin. Workdirs
belong to the calling user, since nothing runs as root, so teardown is a
plain `rm -rf` after the processes are killed.

Two things a docker stack has that this one does not: per-container memory
caps (the OpenSearch heap is still fixed at 400 MB by its JVM options, but
its page cache is the host's to reclaim), and `bootstrap.memory_lock`,
which needs an unlimited memlock ulimit an unprivileged user does not have.
Neither changes what the agent sees.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import shutil
import signal
import socket
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sheldon.benchmarks.orca_stack import (
    HERE,
    REPOSITORY,
    RestoredData,
    Stack,
    _http_ok,
    _jaeger_config,
    _run,
    max_span_age_hours,
)
from sheldon.core.io import opaque_name

logger = logging.getLogger(__name__)

#: How each service is started inside its image: the binary the image's
#: entrypoint names. The compose file gives the same arguments.
SERVICES = ("opensearch", "prometheus", "jaeger", "grafana")

#: One port per listener a stack needs on the shared host network. The
#: block for stack *i* starts at `port_base + i * PORTS_PER_STACK`.
PORTS_PER_STACK = 10
_PORT = {"grafana": 0, "prometheus": 1, "opensearch": 2, "os_transport": 3, "jaeger": 4,
         "jaeger_grpc": 5, "jaeger_otlp": 6, "jaeger_health": 7, "jaeger_query_grpc": 8}


@dataclass
class _Procs:
    """The four children of one stack, to be killed together."""
    procs: dict[str, asyncio.subprocess.Process] = field(default_factory=dict)
    logs: dict[str, Any] = field(default_factory=dict)

    async def stop(self) -> None:
        for p in self.procs.values():
            if p.returncode is None:
                try:
                    os.killpg(p.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
        for p in self.procs.values():
            try:
                await asyncio.wait_for(p.wait(), timeout=20)
            except TimeoutError:
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                await p.wait()
        for f in self.logs.values():
            try:
                f.close()
            except OSError:
                pass


class ApptainerStacks:
    """The stacks that are up, keyed by task id, and the cap on how many."""

    def __init__(self, *, snapshot_cache: Path, workroot: Path, images_dir: Path, restored: Path,
                 max_stacks: int = 3, port_base: int = 31000, max_restores: int = 4,
                 project_prefix: str = "orca") -> None:
        self.snapshot_cache = Path(snapshot_cache).expanduser().resolve()
        self.workroot = Path(workroot).expanduser().resolve()
        self.images = Path(images_dir).expanduser().resolve()
        # A restore is deterministic per snapshot and reads a gigabyte or two
        # of small blobs; the data directory it produces is a couple of hundred
        # large files. Made once per snapshot, before any task uses it, and
        # copied in for every stack on that snapshot. On shared scratch, every
        # node benefits.
        self.store = RestoredData(restored)
        self.max_stacks = max(1, int(max_stacks))
        self.sem = asyncio.Semaphore(self.max_stacks)
        # Restores read the repository's many small blobs; fifteen at once on
        # one spinning disk seek against each other and crawl while the CPU
        # idles. Stacks may all be live; only this many restore at a time.
        self.restore_sem = asyncio.Semaphore(max(1, int(max_restores)))
        self.prefix = project_prefix
        self.port_base = int(port_base)
        self.live: dict[str, Stack] = {}
        self._procs: dict[str, _Procs] = {}
        self._slots: dict[str, int] = {}
        self._lock = asyncio.Lock()

    # -- naming -----------------------------------------------------------

    def project_for(self, task_id: str) -> str:
        """The task's opaque name, not its id: an ORCA id names the fault."""
        return f"{self.prefix}-{opaque_name(task_id)}"

    def workdir_for(self, task_id: str) -> Path:
        return self.workroot / opaque_name(task_id)

    def image(self, service: str) -> Path:
        p = self.images / f"{service}.sif"
        if not p.exists():
            raise FileNotFoundError(f"no {service}.sif under {self.images}")
        return p

    # -- lifecycle --------------------------------------------------------

    async def up(self, task_id: str, snapshot: str) -> Stack:
        if task_id in self.live:
            return self.live[task_id]
        await self.sem.acquire()
        slot = await self._take_slot(task_id)
        try:
            stack = await self._start(task_id, snapshot, slot)
        except BaseException:
            self._keep_failed_logs(task_id, self.workdir_for(task_id))
            await self._destroy(task_id, self.workdir_for(task_id))
            async with self._lock:
                self._slots.pop(task_id, None)
            self.sem.release()
            raise
        async with self._lock:
            self.live[task_id] = stack
        return stack

    async def down(self, task_id: str) -> None:
        stack = self.live.get(task_id)
        if stack is None:
            return
        try:
            await self._destroy(task_id, stack.workdir)
        finally:
            self.live.pop(task_id, None)
            async with self._lock:
                self._slots.pop(task_id, None)
            self.sem.release()

    async def down_all(self) -> None:
        for tid in list(self.live):
            await self.down(tid)

    # -- ports ------------------------------------------------------------

    async def _take_slot(self, task_id: str) -> int:
        """A port block no live stack uses and nothing else on the host has
        bound. Slots are reused as stacks go down."""
        async with self._lock:
            used = set(self._slots.values())
            for slot in range(0, self.max_stacks * 4):
                if slot in used:
                    continue
                base = self.port_base + slot * PORTS_PER_STACK
                if all(_port_free(base + off) for off in _PORT.values()):
                    self._slots[task_id] = slot
                    return slot
        raise RuntimeError(f"no free port block above {self.port_base} for {task_id}")

    def _ports(self, slot: int) -> dict[str, int]:
        base = self.port_base + slot * PORTS_PER_STACK
        return {name: base + off for name, off in _PORT.items()}

    # -- the work ---------------------------------------------------------

    async def _start(self, task_id: str, snapshot: str, slot: int) -> Stack:
        project = self.project_for(task_id)
        workdir = self.workdir_for(task_id)
        prom_src = self.snapshot_cache / "data" / "prometheus" / "snapshots" / snapshot
        if not prom_src.is_dir():
            raise FileNotFoundError(f"no Prometheus snapshot {snapshot} under {prom_src.parent}")
        self._check_images()
        ports = self._ports(slot)
        # Before anything of this task's is up: its own port block is free to
        # carry the restore when the snapshot has not been restored yet.
        await self.restore(snapshot, ports=ports)

        await self._destroy(task_id, workdir)
        prom_data = workdir / "prometheus"
        os_data = workdir / "opensearch-data"
        os_logs = workdir / "opensearch-logs"
        gf_data = workdir / "grafana-data"
        gf_prov = workdir / "grafana-provisioning"
        logs = workdir / "logs"
        for d in (os_data, os_logs, gf_data, logs):
            d.mkdir(parents=True, exist_ok=True)
        # Minutes, not the helper's default two: a few hundred MB, but on a
        # disk other stacks are starting from.
        await _run("cp", "-a", str(prom_src), str(prom_data), timeout=900)
        await _run("chmod", "-R", "u+rwX", str(prom_data), timeout=300)
        # Grafana's provisioning tree, with the datasource URLs of this stack.
        shutil.copytree(HERE / "grafana" / "provisioning", gf_prov)
        _rewrite_datasources(gf_prov / "datasources", ports)
        shutil.copytree(self.images / "grafana-plugins", gf_data / "plugins", dirs_exist_ok=True)
        # A migrated grafana.db, seeded once (scripts/orca_stage_apptainer.sh):
        # many first starts migrating at once on a loaded disk take longer
        # than everything else; a copied database starts in seconds.
        seed = self.images / "grafana-data" / "grafana.db"
        if seed.exists():
            shutil.copy2(seed, gf_data / "grafana.db")
        jaeger_cfg = workdir / "jaeger-config.yml"
        jaeger_cfg.write_text(_jaeger_config_for(ports, max_span_age_hours()))

        procs = _Procs()
        self._procs[task_id] = procs
        logger.info("[%s] starting apptainer stack %s (ports from %d) from snapshot %s",
                    task_id, project, ports["grafana"], snapshot)

        restored = await self.store.take(snapshot, os_data)
        await self._spawn_opensearch(procs, workdir, ports)

        await self._spawn(procs, "prometheus", logs, [
            "apptainer", "exec", "--cleanenv",
            "-B", f"{HERE / 'prometheus-config.yaml'}:/etc/prometheus/prometheus-config.yaml:ro",
            "-B", f"{prom_data}:/prometheus",
            str(self.image("prometheus")), "/bin/prometheus",
            "--config.file=/etc/prometheus/prometheus-config.yaml",
            "--storage.tsdb.path=/prometheus",
            "--storage.tsdb.retention.time=7d",
            f"--web.listen-address=127.0.0.1:{ports['prometheus']}",
            "--web.enable-lifecycle", "--no-web.enable-admin-api", "--web.route-prefix=/",
            "--no-web.enable-otlp-receiver", "--no-web.enable-remote-write-receiver",
            "--enable-feature=exemplar-storage",
        ], {})

        await self._spawn(procs, "grafana", logs, [
            "apptainer", "exec", "--cleanenv",
            "-B", f"{HERE / 'grafana' / 'grafana.ini'}:/etc/grafana/grafana.ini:ro",
            "-B", f"{gf_prov}:/etc/grafana/provisioning:ro",
            "-B", f"{gf_data}:/var/lib/grafana",
            str(self.image("grafana")), "/run.sh",
        ], _grafana_env(ports))

        os_url = f"http://127.0.0.1:{ports['opensearch']}"
        await self._wait(lambda: self._os_health(os_url), "opensearch health", 600, procs)
        await self._wait(lambda: self._os_indices(os_url), "restored indices", 600, procs)
        # Jaeger after OpenSearch is up with its indices, as compose's depends_on
        # (condition: service_healthy) orders it: started alongside, it writes
        # its index templates while the node is still creating its state and
        # the storage extension fails to start.
        await self._spawn(procs, "jaeger", logs, [
            "apptainer", "exec", "--cleanenv",
            "-B", f"{jaeger_cfg}:/etc/jaeger/config.yml:ro",
            str(self.image("jaeger")), "/cmd/jaeger/jaeger-linux", "--config=file:/etc/jaeger/config.yml",
        ], {
            "JAEGER_HOST": "127.0.0.1", "JAEGER_GRPC_PORT": str(ports["jaeger_grpc"]),
            "PROMETHEUS_ADDR": f"127.0.0.1:{ports['prometheus']}",
            "OTEL_COLLECTOR_HOST": "127.0.0.1", "OTEL_COLLECTOR_PORT_HTTP": str(ports["jaeger_otlp"]),
            "OPENSEARCH_HOST": "127.0.0.1", "OPENSEARCH_PORT": str(ports["opensearch"]),
        })

        grafana = f"http://127.0.0.1:{ports['grafana']}"
        await self._wait(lambda: _http_ok(f"{grafana}/api/health"), "grafana health", 900, procs)
        await self._wait(lambda: _http_ok(f"http://127.0.0.1:{ports['jaeger']}/jaeger/ui/api/services"),
                         "jaeger query", 120, procs)
        logger.info("[%s] stack ready at %s (restored %s)", task_id, grafana, restored)
        return Stack(task_id=task_id, project=project, workdir=workdir,
                     grafana_url=grafana, snapshot=snapshot, restored=restored,
                     prometheus_url=f"http://127.0.0.1:{ports['prometheus']}",
                     opensearch_url=os_url,
                     jaeger_url=f"http://127.0.0.1:{ports['jaeger']}/jaeger/ui")

    def _check_images(self) -> None:
        for svc in SERVICES:
            self.image(svc)
        if not (self.images / "opensearch-config" / "config").is_dir():
            raise FileNotFoundError(
                f"no opensearch-config/config under {self.images}: "
                "scripts/orca_stage_apptainer.sh extracts it")
        if not (self.images / "grafana-plugins" / "grafana-opensearch-datasource").is_dir():
            raise FileNotFoundError(
                f"no grafana-plugins/grafana-opensearch-datasource under {self.images}: "
                "scripts/orca_stage_apptainer.sh installs it (a task's Grafana cannot "
                "download it, having no way out of this machine)")

    async def _spawn_opensearch(self, procs: _Procs, workdir: Path, ports: dict[str, int], *,
                                repository: Path | None = None) -> None:
        """OpenSearch on `workdir/opensearch-data`, as a child of this process.

        Its docker entrypoint (given `opensearch`, as the image's CMD does)
        passes any further arguments through to the server, so the dotted
        settings compose gives as environment go on the command line as -E
        flags: apptainer's environment injection rejects a variable name with
        a dot in it, and with one bad name it drops them all.
        DISABLE_SECURITY_PLUGIN becomes -Eplugins.security.disabled=true in
        the entrypoint; the trimmed image has no security plugin anyway. No
        --writable-tmpfs: under that overlay a 750 directory cannot be
        entered, and the only thing OpenSearch writes under its own tree is
        the keystore in config/, so a per-stack copy of config/ is bound in
        writable instead.

        `repository` is the snapshot repository, given only to the OpenSearch
        that restores; a task's has neither the mount nor `path.repo`.
        """
        os_settings = {
            "cluster.name": "demo-cluster", "node.name": "demo-node",
            "discovery.type": "single-node", "bootstrap.memory_lock": "false",
            "cluster.blocks.read_only": "true",
            "http.max_initial_line_length": "64kb",
            "http.host": "127.0.0.1", "http.port": str(ports["opensearch"]),
            "transport.host": "127.0.0.1", "transport.port": str(ports["os_transport"]),
        }
        os_env = {
            "OPENSEARCH_JAVA_OPTS": "-Xms400m -Xmx400m",
            "DISABLE_INSTALL_DEMO_CONFIG": "true", "DISABLE_SECURITY_PLUGIN": "true",
        }
        binds = [
            "-B", f"{workdir / 'opensearch-config'}:/usr/share/opensearch/config",
            "-B", f"{workdir / 'opensearch-data'}:/usr/share/opensearch/data",
            "-B", f"{workdir / 'opensearch-logs'}:/usr/share/opensearch/logs",
        ]
        if repository is not None:
            os_settings["path.repo"] = "/usr/share/opensearch/snapshots"
            binds += ["-B", f"{repository}:/usr/share/opensearch/snapshots:ro"]
        for d in ("opensearch-data", "opensearch-logs", "logs"):
            (workdir / d).mkdir(parents=True, exist_ok=True)
        shutil.copytree(self.images / "opensearch-config" / "config", workdir / "opensearch-config")
        await self._spawn(procs, "opensearch", workdir / "logs", [
            "apptainer", "exec", "--cleanenv", "--pwd", "/usr/share/opensearch", *binds,
            str(self.image("opensearch")), "./opensearch-docker-entrypoint.sh", "opensearch",
            *[f"-E{k}={v}" for k, v in os_settings.items()],
        ], os_env)

    # -- the restore ------------------------------------------------------

    async def restore(self, snapshot: str, *, ports: dict[str, int] | None = None) -> str:
        """Make sure `snapshot` is in the restored-data store; the name restored.

        The restore runs in an OpenSearch of its own, the only one that has
        the snapshot repository, which is stopped before its data directory is
        kept. No agent is running against it at any point. `ports` is the
        port block it may listen on; without one, a free block is taken.
        """
        async with self.store.lock(snapshot):
            done = self.store.restored(snapshot)
            if done is not None:
                return done
            async with self.restore_sem:
                if ports is not None:
                    return await self._restore_pass(snapshot, ports)
                key = f"restore:{snapshot.lower()}"
                slot = await self._take_slot(key)
                try:
                    return await self._restore_pass(snapshot, self._ports(slot))
                finally:
                    async with self._lock:
                        self._slots.pop(key, None)

    async def _restore_pass(self, snapshot: str, ports: dict[str, int]) -> str:
        os_repo = self.snapshot_cache / "data" / "opensearch-repo-snapshots"
        if not os_repo.is_dir():
            raise FileNotFoundError(f"no OpenSearch snapshot repository at {os_repo}")
        self._check_images()
        workdir = self.workroot / f"restore-{snapshot.lower()}"
        if workdir.exists():
            shutil.rmtree(workdir, ignore_errors=True)
        workdir.mkdir(parents=True)
        procs = _Procs()
        os_url = f"http://127.0.0.1:{ports['opensearch']}"
        logger.info("restoring snapshot %s into the restored-data store", snapshot)
        try:
            await self._spawn_opensearch(procs, workdir, ports, repository=os_repo)
            await self._wait(lambda: self._os_health(os_url), "opensearch health", 600, procs)
            await _os(os_url, "PUT", f"/_snapshot/{REPOSITORY}?verify=false",
                      {"type": "fs", "settings": {"location": "/usr/share/opensearch/snapshots",
                                                  "readonly": True}})
            restored = await self._restore(os_url, snapshot)
            await self._wait(lambda: self._os_indices(os_url), "restored indices", 1200, procs)
            # The registration lives in the cluster state, which is in the data
            # directory: left there, every task's OpenSearch would start with a
            # repository pointing at a path it does not have.
            await _os(os_url, "DELETE", f"/_snapshot/{REPOSITORY}")
            # Stopped cleanly, so the data directory is consistent to copy.
            await procs.stop()
            staging = self.store.staging(snapshot)
            try:
                await _run("cp", "-a", str(workdir / "opensearch-data"), str(staging / "data"),
                           timeout=1800)
                published = self.store.publish(snapshot, restored, staging)
            except BaseException:
                shutil.rmtree(staging, ignore_errors=True)
                raise
            if not published:
                shutil.rmtree(staging, ignore_errors=True)
            return self.store.restored(snapshot) or restored
        except BaseException:
            self._keep_failed_logs(f"restore-{snapshot.lower()}", workdir, name=workdir.name)
            raise
        finally:
            await procs.stop()
            shutil.rmtree(workdir, ignore_errors=True)

    async def _spawn(self, procs: _Procs, name: str, logs: Path, argv: list[str],
                     env: dict[str, str]) -> None:
        """One service as a child in its own process group, output to a log
        file in the workdir. `--cleanenv` keeps the host environment out;
        the service's own variables go in as APPTAINERENV_*. Started in the
        log directory: apptainer mounts the directory it is started in, and
        that must not be wherever the run was launched from."""
        log = open(logs / f"{name}.log", "ab")  # noqa: SIM115 - closed by _Procs.stop
        procs.logs[name] = log
        child_env = {k: v for k, v in os.environ.items()
                     if k in ("PATH", "HOME", "USER", "TMPDIR", "APPTAINER_CACHEDIR", "APPTAINER_TMPDIR")}
        child_env.update({f"APPTAINERENV_{k}": v for k, v in env.items()})
        procs.procs[name] = await asyncio.create_subprocess_exec(
            *argv, env=child_env, cwd=str(logs), stdout=log, stderr=asyncio.subprocess.STDOUT,
            start_new_session=True)

    async def _restore(self, os_url: str, snapshot: str) -> str:
        name = snapshot.lower()
        listing = await _os(os_url, "GET", f"/_snapshot/{REPOSITORY}/{name}*")
        have = {s.get("snapshot") for s in (listing or {}).get("snapshots", [])}
        chosen = f"{name}-consolidated" if f"{name}-consolidated" in have else name
        if chosen not in have:
            raise RuntimeError(f"snapshot {name} is not in the OpenSearch repository")
        out = await _os(os_url, "POST",
                        f"/_snapshot/{REPOSITORY}/{chosen}/_restore?wait_for_completion=true",
                        # Several restores at once read the whole repository
                        # together; over a network filesystem one can take
                        # most of fifteen minutes.
                        {"indices": "*", "include_global_state": False}, timeout=2400)
        snap = (out or {}).get("snapshot") or {}
        shards = snap.get("shards") or {}
        if shards and shards.get("failed"):
            raise RuntimeError(f"restore of {chosen} failed on {shards['failed']} shard(s)")
        return chosen

    async def _destroy(self, task_id: str, workdir: Path) -> None:
        procs = self._procs.pop(task_id, None)
        if procs is not None:
            await procs.stop()
        if workdir.exists():
            shutil.rmtree(workdir, ignore_errors=True)
            if workdir.exists():
                await _run("rm", "-rf", str(workdir), check=False)
            if workdir.exists():
                raise RuntimeError(f"could not remove the previous stack workdir {workdir}")

    def _keep_failed_logs(self, task_id: str, workdir: Path, *, name: str | None = None) -> None:
        """A stack that failed to come up is torn down, and its service logs
        with it; keep them under `workroot/failed/` so the cause survives."""
        logs = workdir / "logs"
        if not logs.is_dir():
            return
        dest = self.workroot / "failed" / f"{name or opaque_name(task_id)}-{int(time.time())}"
        try:
            shutil.copytree(logs, dest)
            logger.warning("[%s] stack failed; service logs kept under %s", task_id, dest)
        except OSError:
            pass

    async def _os_health(self, os_url: str) -> bool:
        out = await _os(os_url, "GET", "/_cluster/health", check=False)
        return bool(out) and out.get("status") in ("green", "yellow")

    async def _os_indices(self, os_url: str) -> bool:
        out = await _os(os_url, "GET", "/_cat/indices?format=json", check=False)
        return isinstance(out, list) and any(
            str(i.get("index", "")).startswith(("otel-logs", "jaeger")) for i in out)

    @staticmethod
    async def _wait(probe, what: str, seconds: float, procs: _Procs | None = None) -> None:
        """Poll `probe` until it is true; give up after `seconds`, or at once
        if a service of the stack has exited -- a Grafana that died on a
        locked database is not going to become healthy in fifteen minutes."""
        deadline = asyncio.get_event_loop().time() + seconds
        while True:
            try:
                if await probe():
                    return
            except Exception:
                pass
            if procs is not None:
                dead = [n for n, p in procs.procs.items() if p.returncode is not None]
                if dead:
                    raise RuntimeError(f"{', '.join(dead)} exited while waiting for {what}")
            if asyncio.get_event_loop().time() > deadline:
                raise TimeoutError(f"gave up waiting for {what} after {seconds:.0f}s")
            await asyncio.sleep(3)


# -- helpers ------------------------------------------------------------------

def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


#: An outbound proxy that is not there (the discard port, where nothing listens).
NO_WAY_OUT = "http://127.0.0.1:9"


def _grafana_env(ports: dict[str, int]) -> dict[str, str]:
    """Grafana's settings for one task's stack.

    The agent holds Grafana's admin login, as upstream's instruction gives it,
    and an admin can add a datasource that names any address; Grafana would
    then fetch from it on the agent's behalf, from outside the agent's network
    jail. Every request Grafana makes to another machine is therefore sent to
    a proxy that does not exist, and fails. Its own three backends are on
    loopback, which is never proxied -- and so, for the same reason, another
    port on this machine is still within Grafana's reach."""
    return {
        "GF_SERVER_HTTP_ADDR": "127.0.0.1", "GF_SERVER_HTTP_PORT": str(ports["grafana"]),
        "GF_PATHS_DATA": "/var/lib/grafana", "GF_PATHS_LOGS": "/var/lib/grafana/log",
        "GF_PATHS_PLUGINS": "/var/lib/grafana/plugins",
        "GF_PATHS_PROVISIONING": "/etc/grafana/provisioning",
        # SQLite on a slow shared disk with other Grafanas starting: WAL
        # mode and retries, or its lock timeout expires ("database is
        # locked") and it exits.
        "GF_DATABASE_WAL": "true", "GF_DATABASE_QUERY_RETRIES": "10",
        "GF_DATABASE_TRANSACTION_RETRIES": "10",
        "HTTP_PROXY": NO_WAY_OUT, "HTTPS_PROXY": NO_WAY_OUT,
    }


def _rewrite_datasources(d: Path, ports: dict[str, int]) -> None:
    """The provisioning files name the compose services by hostname; on the
    host network they are localhost ports."""
    subs = {
        "http://prometheus:9090": f"http://127.0.0.1:{ports['prometheus']}",
        "http://jaeger:16686/jaeger/ui": f"http://127.0.0.1:{ports['jaeger']}/jaeger/ui",
        "http://opensearch:9200/": f"http://127.0.0.1:{ports['opensearch']}/",
        "http://opensearch:9200": f"http://127.0.0.1:{ports['opensearch']}",
    }
    for f in d.glob("*.y*ml"):
        text = f.read_text(encoding="utf-8")
        for old, new in subs.items():
            text = text.replace(old, new)
        f.write_text(text, encoding="utf-8")


def _jaeger_config_for(ports: dict[str, int], hours: int) -> str:
    """The snapshot Jaeger config with this stack's listeners: the query
    server and the health check must not take the default ports, which
    another stack on the same host already has."""
    text = _jaeger_config(hours)
    text = text.replace("endpoint: 0.0.0.0:13133", f"endpoint: 127.0.0.1:{ports['jaeger_health']}")
    text = re.sub(
        r"(\n  jaeger_query:\n)",
        rf"\1    http:\n      endpoint: 127.0.0.1:{ports['jaeger']}\n"
        rf"    grpc:\n      endpoint: 127.0.0.1:{ports['jaeger_query_grpc']}\n",
        text, count=1,
    )
    return text


async def _os(os_url: str, method: str, path: str, body: dict[str, Any] | None = None, *,
              timeout: float = 120, check: bool = True) -> Any:
    argv = ["curl", "-s", "-X", method, f"{os_url}{path}", "-H", "Content-Type: application/json"]
    if body is not None:
        argv += ["-d", json.dumps(body)]
    text = await _run(*argv, timeout=timeout, check=check)
    try:
        return json.loads(text) if text.strip() else None
    except json.JSONDecodeError:
        return None
