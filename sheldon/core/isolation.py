"""Filesystem isolation for anything that runs an agent's commands.

An agent with a shell can read whatever the user running the harness can
read, and it goes looking: for the answer file of its own task, the task
manifest, the grading material, earlier runs' outputs -- none of which
`Task.blind()` can stop, because the leak is the filesystem, not the task
object. Copying the source elsewhere does not help while any path the agent is
shown names the repo or `/tmp` holds other sessions' copies.

A `Sandbox` is the answer to that: the command runs under bubblewrap in a
fresh mount namespace that holds the system directories read-only, a private
`/tmp`, and only the paths the benchmark declares -- read-only for what the
agent may inspect, writable for what it must produce. The environment is
cleared and rebuilt from what is declared, so no repo path rides in through
`PWD` or `VIRTUAL_ENV`. The network is shared by default: an engine that brings
its own shell has to reach its model endpoint from inside. A sandbox with an
`egress_socket` gets no network but its task's egress proxy.

The benchmark declares the sandbox, on the probe that runs commands, so every
method is held to the same visibility; an engine that brings its own shell
(`codex`) reads the declaration off `ctx.tools` and wraps itself in it. Asking
for isolation where bubblewrap is missing is an error, never a silent fallback
to the host filesystem.
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

#: The system, visible read-only to every sandbox. Nothing under a user's home.
SYSTEM_READ_ONLY = ("/usr", "/etc")
#: Mounted when present. On systemd hosts `/etc/resolv.conf` points into this
#: directory, and without it every hostname fails to resolve.
SYSTEM_READ_ONLY_TRY = ("/run/systemd/resolve",)
#: Merged-usr hosts make these symlinks into /usr; older hosts keep them as dirs.
SYSTEM_TOP_DIRS = ("/bin", "/sbin", "/lib", "/lib32", "/lib64", "/libx32")
SAFE_PATH = "/usr/local/bin:/usr/bin:/bin"
#: Where the egress proxy listens inside a network-locked sandbox.
EGRESS_PROXY_HOST = "127.0.0.1"
EGRESS_PROXY_PORT = 8888
EGRESS_PROXY_ADDRESS = f"http://{EGRESS_PROXY_HOST}:{EGRESS_PROXY_PORT}"
#: The proxy's Unix socket, as the sandbox sees it.
SANDBOX_EGRESS_SOCKET = "/run/sheldon-egress.sock"
#: Runs before the agent's command in a network-locked sandbox: a loopback
#: listener that forwards to the proxy's socket, then the command itself. The
#: listener dies with the sandbox's PID namespace when the command ends.
#: The agent shares that namespace and can signal the listener: a broad
#: `pkill -f run.sh` matches `/run/sheldon-egress.sock` in socat's command line.
#: So a keeper restarts socat, and the keeper's own command line holds only
#: variable names, which such a pattern does not match.
_EGRESS_KEEPER_LOOP = ('while :; do "$B" "TCP-LISTEN:$P,bind=$H,fork,reuseaddr" "UNIX-CONNECT:$S" 2>/dev/null; '
                       "sleep 0.1; done")
_EGRESS_BRIDGE = (
    f"(export B=socat H={EGRESS_PROXY_HOST} P={EGRESS_PROXY_PORT} S={SANDBOX_EGRESS_SOCKET}; "
    f"exec -a egress-keeper /bin/bash -c '{_EGRESS_KEEPER_LOOP}') &\n"
    "for _ in $(seq 200); do\n"
    f"    (: </dev/tcp/{EGRESS_PROXY_HOST}/{EGRESS_PROXY_PORT}) 2>/dev/null && break\n"
    "    sleep 0.01\n"
    "done\n"
    'exec "$@"\n'
)


def available() -> bool:
    """Whether bubblewrap is installed. User namespaces must also be allowed,
    which a failed wrap reports on its own."""
    return shutil.which("bwrap") is not None


def _norm(paths: Iterable[str | Path | None]) -> tuple[str, ...]:
    out: list[str] = []
    for p in paths:
        if not p:
            continue
        s = str(Path(p).expanduser().resolve())
        if s not in out:
            out.append(s)
    return tuple(out)


@dataclass(frozen=True)
class Sandbox:
    """What an agent's commands may see: paths read-only, paths writable, and
    the environment variables it is given. Everything else does not exist."""

    read_only: tuple[str, ...] = ()
    writable: tuple[str, ...] = ()
    env: tuple[tuple[str, str], ...] = ()
    #: Scheduling niceness for everything the agent runs, 0 for none. An
    #: agent's own runs of a program share the host with the evaluator, whose
    #: time limit is wall clock: on a loaded host, programs that finish in
    #: time alone are killed at the limit. A niced agent yields the core to
    #: the evaluation.
    nice: int = 0
    #: A Unix socket that reaches the task's egress proxy (`sheldon.core.egress`).
    #: When set, the command gets a network namespace of its own, with loopback
    #: only, and the proxy appears in it at `EGRESS_PROXY_ADDRESS`: a client that
    #: ignores the proxy variables reaches nothing.
    egress_socket: str = ""
    #: Whether `/tmp` is the working directory's `.tmp` folder, kept from one command to the next, instead of a
    #: fresh empty `/tmp` for each command. Each task has its own working directory, so no task sees another's.
    persistent_tmp: bool = False

    @classmethod
    def of(
        cls,
        read_only: Iterable[str | Path | None] = (),
        writable: Iterable[str | Path | None] = (),
        env: Mapping[str, str] | None = None,
        nice: int = 0,
        egress_socket: str | Path = "",
        persistent_tmp: bool = False,
    ) -> Sandbox:
        return cls(_norm(read_only), _norm(writable), tuple(sorted((env or {}).items())), int(nice),
                   str(egress_socket or ""), bool(persistent_tmp))

    def merged(self, other: Sandbox) -> Sandbox:
        """Two declarations, as one: the union of paths; `other` wins on env and egress."""
        return Sandbox(
            _norm([*self.read_only, *other.read_only]),
            _norm([*self.writable, *other.writable]),
            tuple(sorted({**dict(self.env), **dict(other.env)}.items())),
            max(self.nice, other.nice),
            other.egress_socket or self.egress_socket,
            self.persistent_tmp or other.persistent_tmp,
        )

    def wrap(
        self,
        argv: list[str],
        *,
        chdir: str | Path,
        env: Mapping[str, str] | None = None,
        extra_read_only: Iterable[str | Path | None] = (),
        extra_writable: Iterable[str | Path | None] = (),
    ) -> list[str]:
        """`argv` as a bubblewrap command line honouring this sandbox.

        `extra_*` are the caller's own paths -- an engine's working directory,
        a probe's retrieval index -- mounted beside the declared ones. Extra
        read-only paths are mounted only if they exist; declared ones must
        exist, and a missing one fails the command rather than hiding it.
        Writable paths are created first. Mount order matters: the private
        `/tmp` goes down before anything that lives under `/tmp` is bound.
        """
        bwrap = shutil.which("bwrap")
        if bwrap is None:
            raise RuntimeError(
                "isolation was requested but bubblewrap (`bwrap`) is not installed; "
                "refusing to run an agent against the host filesystem"
            )
        out = [bwrap, "--unshare-pid", "--unshare-ipc", "--die-with-parent", "--new-session"]
        if self.egress_socket:
            out += ["--unshare-net"]
        for top in SYSTEM_TOP_DIRS:
            p = Path(top)
            if p.is_symlink():
                out += ["--symlink", os.readlink(p), top]
            elif p.is_dir():
                out += ["--ro-bind", top, top]
        for d in SYSTEM_READ_ONLY:
            out += ["--ro-bind", d, d]
        for d in SYSTEM_READ_ONLY_TRY:
            out += ["--ro-bind-try", d, d]
        out += ["--proc", "/proc", "--dev", "/dev"]
        if self.persistent_tmp and str(chdir) != "/tmp":
            kept = Path(chdir) / ".tmp"
            kept.mkdir(parents=True, exist_ok=True)
            out += ["--bind", str(kept), "/tmp"]
        else:
            out += ["--tmpfs", "/tmp"]
        for p in self.read_only:
            out += ["--ro-bind", p, p]
        for p in _norm(extra_read_only):
            out += ["--ro-bind-try", p, p]
        for p in _norm([*self.writable, *extra_writable]):
            Path(p).mkdir(parents=True, exist_ok=True)
            out += ["--bind", p, p]
        if self.egress_socket:
            out += ["--bind", self.egress_socket, SANDBOX_EGRESS_SOCKET]
        out += ["--clearenv", "--setenv", "PATH", SAFE_PATH, "--setenv", "LANG", "C.UTF-8",
                "--setenv", "HOME", "/tmp"]
        for key, value in [*self.env, *(env or {}).items()]:
            out += ["--setenv", key, str(value)]
        if getattr(os, "geteuid", lambda: -1)() == 0:
            # bwrap run as root passes its capabilities on; the command keeps
            # root's file rights but cannot remount or reconfigure the network.
            out += ["--cap-drop", "CAP_SYS_ADMIN", "--cap-drop", "CAP_NET_ADMIN"]
        if self.egress_socket:
            argv = ["/bin/bash", "-c", _EGRESS_BRIDGE, "egress-bridge", *argv]
        out += ["--chdir", str(chdir), "--", *argv]
        if self.nice:
            # Outside bwrap, so the sandbox needs no `nice` of its own and
            # every process the command starts inherits the priority.
            out = [shutil.which("nice") or "nice", "-n", str(self.nice), *out]
        return out
