#!/usr/bin/env bash
# Run sheldon inside the BioMysteryBench container (macOS, Linux, or Git Bash on Windows).
# Arguments go to `sheldon`. run.ps1 is the same for Windows PowerShell.
#
#   docker/biomystery/run.sh check -b biomysterybench
#   docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/base.yaml
#   docker/biomystery/run.sh report
#   REBUILD=1 docker/biomystery/run.sh ...      # after editing the Dockerfile
#
# The repository is mounted at /work/sheldon, so runs/, data/ and .env are the
# host's and code edits take effect without a rebuild. The LLM cache lives on a
# Docker volume rather than the bind mount: SQLite's WAL is unreliable across
# the macOS file-sharing layer.
#
# bubblewrap needs to make mount namespaces, and to bring up loopback in the
# network namespace of a locked sandbox, which Docker's default seccomp and
# capability set forbid; the flags below allow exactly that much.
#
# Optional environment:
# Images: `sheldon-biomystery-batch` (Dockerfile, the image the 61-62b runs used) for API runs;
# with a Claude login, or SHELDON_EGRESS=1, the egress layer on top of it (egress.Dockerfile:
# socat, mitmproxy, pytest), and with a login the Claude Code CLI on top of that.
#
#   CLAUDE_CODE_OAUTH_TOKEN   (from `claude setup-token`) for configs with `provider: claude-cli` or
#                             `engine: claude-cli`: use the image with the Claude Code CLI
#                             (claude-code.Dockerfile) and pass the token to it.
#   SHELDON_EGRESS=1          the egress layer without a login, for an API config with
#                             `benchmark_opts.egress: true`.
#   CLAUDE_CODE_LOGIN=1       the same with no token: pass the login folder CLAUDE_CODE_CONFIG_DIR
#                             (default claude-config/ in the repo), which must hold .credentials.json.
#                             macOS keeps the CLI login in the Keychain, not in a folder, so on macOS
#                             use the token.
#   SHELDON_DATA              host folder with the benchmark data, mounted at /data/sheldon.
#   SHELDON_RUNS_HOST         host folder for runs/ (task workspaces can be many GB).
#   SHELDON_WORKSPACE_VOLUME  Docker volume for the task workspaces, mounted at /workspaces.
#   SHELDON_MEMORY            memory limit of the container, for example 3g.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
image=sheldon-biomystery-batch

opts=()
claude_login="${CLAUDE_CODE_LOGIN:-}${CLAUDE_CODE_OAUTH_TOKEN:-}"
if [ -n "$claude_login" ]; then
    if [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then
        # `-e NAME` with no value copies it from this shell, so the token is not on the command line.
        opts+=(-e CLAUDE_CODE_OAUTH_TOKEN)
    else
        config_dir="${CLAUDE_CODE_CONFIG_DIR:-$repo/claude-config}"
        if [ ! -f "$config_dir/.credentials.json" ]; then
            echo "No Claude Code login: set CLAUDE_CODE_OAUTH_TOKEN (claude setup-token), or log in to $config_dir." >&2
            exit 1
        fi
        config_dir="$(cd "$config_dir" && pwd)"
        opts+=(-v "$config_dir":/claude-config -e SHELDON_CLAUDE_CONFIG_DIR=/claude-config)
    fi
fi

if [ -n "${REBUILD:-}" ] || ! docker image inspect "$image" >/dev/null 2>&1; then
    docker build -t "$image" -f "$here/Dockerfile" "$repo"
fi
if [ -n "$claude_login" ] || [ -n "${SHELDON_EGRESS:-}" ]; then
    base="$image"
    image=sheldon-biomystery-batch-egress
    if [ -n "${REBUILD:-}" ] || ! docker image inspect "$image" >/dev/null 2>&1; then
        docker build -t "$image" --build-arg BASE="$base" -f "$here/egress.Dockerfile" "$here"
    fi
fi
if [ -n "$claude_login" ]; then
    base="$image"
    image=sheldon-biomystery-batch-claude-code
    if [ -n "${REBUILD:-}" ] || ! docker image inspect "$image" >/dev/null 2>&1; then
        docker build -t "$image" --build-arg BASE="$base" -f "$here/claude-code.Dockerfile" "$here"
    fi
fi
if [ -n "${SHELDON_DATA:-}" ]; then
    opts+=(-v "$(cd "$SHELDON_DATA" && pwd)":/data/sheldon -e SHELDON_DATA=/data/sheldon)
fi
if [ -n "${SHELDON_RUNS_HOST:-}" ]; then
    mkdir -p "$SHELDON_RUNS_HOST"
    opts+=(-v "$(cd "$SHELDON_RUNS_HOST" && pwd)":/work/sheldon/runs)
fi
if [ -n "${SHELDON_WORKSPACE_VOLUME:-}" ]; then
    opts+=(-v "$SHELDON_WORKSPACE_VOLUME":/workspaces -e SHELDON_WORKSPACES=/workspaces)
fi
if [ -n "${SHELDON_MEMORY:-}" ]; then
    # When a task goes over the limit, the kernel ends a process in this container only.
    opts+=(--memory "$SHELDON_MEMORY" --memory-swap "$SHELDON_MEMORY")
fi
# All runs share the plan gate (sheldon/core/plan_gate.py): the plan-limit readings of every CLI call go to one
# file under runs/; when the plan limit is reached, calls wait for the reset and the sessions then go on.
opts+=(-e SHELDON_PLAN_STATE=/work/sheldon/runs/.plan_state.json)

tty=()
[ -t 0 ] && [ -t 1 ] && tty=(-it)
# `${tty[@]+...}`: macOS's bash 3.2 calls an empty array unbound under `set -u`.
# --init puts a small init as PID 1, which reaps the ended sandbox processes of each shell call.
exec docker run --rm --init ${tty[@]+"${tty[@]}"} \
    --cap-add SYS_ADMIN --cap-add NET_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
    -v "$repo":/work/sheldon \
    -v sheldon-biomystery-batch-cache:/var/cache/sheldon \
    -e SHELDON_CACHE=/var/cache/sheldon/llm.db \
    "${opts[@]}" \
    "$image" "$@"
