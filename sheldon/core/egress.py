"""One task's network: an HTTP(S) proxy held to the task's allowed hosts, with a log.

`TaskEgress` runs a `mitmdump` for the task (`egress_addon.py`), which refuses
hosts outside the list and logs every request with its full URL; HTTPS is
decrypted with the CA that `docker/biomystery/` puts in the image's trust store.
A `socat` bridge puts the proxy on a Unix socket, which a sandbox with
`egress_socket` mounts as its only way out (`sheldon.core.isolation`).

Hosts are the only rule enforced here. What the agent looked up on an allowed
host is the judge's question, and the log is its evidence.

With `cache_dir`, the proxy also keeps downloads in that directory, which the
proxies of other tasks and containers can share (`download_cache.py`), and
serves a repeat GET of the same URL from it, whole or a byte range. `TaskEgress`
then also runs a file server on 127.0.0.1 over the directory
(`cache_file_server.py`, which answers byte ranges), which the addon sends the
cached requests to. The host check comes before the cache, so a refused host is
never served from it, and a hit is logged with its original URL and
`"cache": "hit"`. Without `cache_dir` there is no file server and no cache.
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import uuid
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from sheldon.core.download_cache import DEFAULT_MAX_BYTES as DEFAULT_CACHE_MAX_BYTES
from sheldon.core.isolation import EGRESS_PROXY_ADDRESS

ADDON = Path(__file__).with_name("egress_addon.py")
#: The image's trust store, which holds the proxy's CA (docker/biomystery/Dockerfile).
SYSTEM_CA_BUNDLE = "/etc/ssl/certs/ca-certificates.crt"
#: The proxy's CA, key included; outside every sandbox mount.
DEFAULT_CA_DIR = "/opt/egress-ca"
START_TIMEOUT_SECONDS = 30.0
#: Starts of a proxy that exited before it listened, and the wait between them.
START_ATTEMPTS = 3
START_RETRY_SECONDS = 10.0
#: The variables that turn the addon's download cache on.
CACHE_VARIABLES = ("SHELDON_EGRESS_CACHE", "SHELDON_EGRESS_CACHE_SERVER", "SHELDON_EGRESS_CACHE_MAX_BYTES")


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait(ready, what: str, process: subprocess.Popen) -> None:
    deadline = time.monotonic() + START_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        if ready():
            return
        if process.poll() is not None:
            raise RuntimeError(f"{what} exited with code {process.returncode} before it was ready")
        time.sleep(0.05)
    raise RuntimeError(f"{what} was not ready after {START_TIMEOUT_SECONDS:.0f} s")


def _is_listening(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.2):
            return True
    except OSError:
        return False


def proxy_environment() -> dict[str, str]:
    """The variables that send a sandboxed command's clients to the proxy and make them trust its CA."""
    return {
        "HTTP_PROXY": EGRESS_PROXY_ADDRESS, "HTTPS_PROXY": EGRESS_PROXY_ADDRESS,
        "http_proxy": EGRESS_PROXY_ADDRESS, "https_proxy": EGRESS_PROXY_ADDRESS,
        "ALL_PROXY": EGRESS_PROXY_ADDRESS, "all_proxy": EGRESS_PROXY_ADDRESS,
        "NO_PROXY": "localhost,127.0.0.1", "no_proxy": "localhost,127.0.0.1",
        # Clients with a CA bundle of their own (conda's Python, pip, micromamba, R's curl).
        "SSL_CERT_FILE": SYSTEM_CA_BUNDLE, "REQUESTS_CA_BUNDLE": SYSTEM_CA_BUNDLE,
        "CURL_CA_BUNDLE": SYSTEM_CA_BUNDLE, "PIP_CERT": SYSTEM_CA_BUNDLE,
        "CONDA_SSL_VERIFY": SYSTEM_CA_BUNDLE, "MAMBA_SSL_VERIFY": SYSTEM_CA_BUNDLE,
    }


class TaskEgress:
    """A task's proxy and its bridge, from `start()` to `stop()`; also a context manager."""

    def __init__(
        self, allowed_hosts: list[str], directory: Path, *, ca_dir: str | Path = DEFAULT_CA_DIR,
        body_unlogged_hosts: Iterable[str] = (), cache_dir: str | Path | None = None,
        cache_max_bytes: int = DEFAULT_CACHE_MAX_BYTES,
    ) -> None:
        self.allowed_hosts = sorted({h.strip().lower() for h in allowed_hosts if h.strip()})
        self.body_unlogged_hosts = sorted({h.strip().lower() for h in body_unlogged_hosts if h.strip()})
        self.directory = Path(directory)
        self.log_path = self.directory / "egress.jsonl"
        self.ca_dir = Path(ca_dir)
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.cache_max_bytes = int(cache_max_bytes)
        # Short and outside the run folder: a Unix socket path is limited to 108 bytes.
        self.socket = Path("/tmp") / f"sheldon-egress-{uuid.uuid4().hex[:12]}.sock"
        self._processes: list[subprocess.Popen] = []

    def start(self) -> TaskEgress:
        for tool in ("mitmdump", "socat"):
            if shutil.which(tool) is None:
                raise RuntimeError(f"the egress proxy needs `{tool}`; run inside docker/biomystery/")
        self.directory.mkdir(parents=True, exist_ok=True)
        self.log_path.touch()
        (self.directory / "allowed_hosts.json").write_text(json.dumps(self.allowed_hosts, indent=2), encoding="utf-8")
        env = {**os.environ, "SHELDON_EGRESS_HOSTS": ",".join(self.allowed_hosts),
               "SHELDON_EGRESS_BODY_UNLOGGED_HOSTS": ",".join(self.body_unlogged_hosts),
               "SHELDON_EGRESS_LOG": str(self.log_path)}
        for name in CACHE_VARIABLES:
            env.pop(name, None)
        if self.cache_dir is not None:
            env.update(self._start_file_server())
        # Bodies over 1 MB stream through: held in memory, a large download can take
        # the proxy into the out-of-memory killer.
        # A bind-mounted repository can fail a read for a moment (mitmdump then reports
        # "No such script"), so a proxy that exits before it listens is started again.
        for attempt in range(1, START_ATTEMPTS + 1):
            port = _free_port()
            with open(self.directory / "mitmdump.log", "ab") as out:
                proxy = subprocess.Popen(
                    ["mitmdump", "--listen-host", "127.0.0.1", "--listen-port", str(port),
                     "--set", f"confdir={self.ca_dir}", "--set", "connection_strategy=lazy",
                     "--set", "termlog_verbosity=warn", "--set", "stream_large_bodies=1m", "-s", str(ADDON)],
                    env=env, stdout=out, stderr=subprocess.STDOUT)
            try:
                _wait(lambda: _is_listening(port), "mitmdump", proxy)
                break
            except RuntimeError:
                if proxy.poll() is None:
                    proxy.kill()
                if attempt == START_ATTEMPTS:
                    self.stop()
                    raise
                time.sleep(START_RETRY_SECONDS)
        self._processes.append(proxy)
        bridge = subprocess.Popen(
            ["socat", f"UNIX-LISTEN:{self.socket},fork,mode=600,unlink-early", f"TCP:127.0.0.1:{port}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self._processes.append(bridge)
        _wait(self.socket.exists, "socat", bridge)
        return self

    def _start_file_server(self) -> dict[str, str]:
        """Start the file server over the cache directory; the variables that point the addon at it."""
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        port = _free_port()
        server = subprocess.Popen(
            # -I: the script's folder holds `types.py`, which must not shadow the standard library's.
            [sys.executable, "-I", str(Path(__file__).with_name("cache_file_server.py")), "--bind", "127.0.0.1",
             "--directory", str(self.cache_dir), str(port)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self._processes.append(server)
        try:
            _wait(lambda: _is_listening(port), "the download cache's file server", server)
        except RuntimeError:
            self.stop()
            raise
        return {"SHELDON_EGRESS_CACHE": str(self.cache_dir),
                "SHELDON_EGRESS_CACHE_SERVER": f"127.0.0.1:{port}",
                "SHELDON_EGRESS_CACHE_MAX_BYTES": str(self.cache_max_bytes)}

    def stop(self) -> None:
        for process in reversed(self._processes):
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
        self._processes.clear()
        self.socket.unlink(missing_ok=True)

    def requests(self) -> list[dict[str, Any]]:
        """Every logged request, in order."""
        if not self.log_path.exists():
            return []
        rows = []
        for line in self.log_path.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return rows

    def __enter__(self) -> TaskEgress:
        return self.start()

    def __exit__(self, *exc: object) -> None:
        self.stop()
