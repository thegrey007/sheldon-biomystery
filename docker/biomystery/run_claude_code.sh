#!/usr/bin/env bash
# Run stock Claude Code on one BioMysteryBench problem inside the BioMysteryBench
# container, with the harness's sandbox and network lock (macOS, Linux, Git Bash).
# See scripts/run_claude_code.py. run_claude_code.ps1 is the same for Windows PowerShell.
#
#   docker/biomystery/run_claude_code.sh hb012 --model claude-sonnet-5-5
#   REBUILD=1 docker/biomystery/run_claude_code.sh ...   # after editing claude-code.Dockerfile
#
# The login is CLAUDE_CODE_OAUTH_TOKEN (from `claude setup-token`) when set, else a
# Claude Code config folder of its own (default claude-config/ in the repo;
# CLAUDE_CODE_CONFIG_DIR overrides it), so the user's CLAUDE.md, hooks, plugins and
# MCP servers stay out of the run. macOS keeps the CLI login in the Keychain, so on
# macOS use the token.
# SHELDON_DATA, when set, is the host folder that holds the benchmark data; it is
# mounted at /data/sheldon.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
image=sheldon-biomystery-claude-code

opts=()
if [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then
    opts+=(-e CLAUDE_CODE_OAUTH_TOKEN)
else
    config_dir="${CLAUDE_CODE_CONFIG_DIR:-$repo/claude-config}"
    if [ ! -f "$config_dir/.credentials.json" ]; then
        echo "No Claude Code login: set CLAUDE_CODE_OAUTH_TOKEN (claude setup-token), or log in to $config_dir." >&2
        exit 1
    fi
    opts+=(-v "$(cd "$config_dir" && pwd)":/claude-config)
fi
if [ -n "${SHELDON_DATA:-}" ]; then
    opts+=(-v "$(cd "$SHELDON_DATA" && pwd)":/data/sheldon -e SHELDON_DATA=/data/sheldon)
fi

if ! docker image inspect sheldon-biomystery >/dev/null 2>&1; then
    docker build -t sheldon-biomystery -f "$here/Dockerfile" "$repo"
fi
if [ -n "${REBUILD:-}" ] || ! docker image inspect "$image" >/dev/null 2>&1; then
    docker build -t "$image" -f "$here/claude-code.Dockerfile" "$here"
fi

exec docker run --rm \
    --cap-add SYS_ADMIN --cap-add NET_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
    -v "$repo":/work/sheldon \
    "${opts[@]}" \
    --entrypoint /opt/harness/bin/python \
    "$image" scripts/run_claude_code.py "$@"
