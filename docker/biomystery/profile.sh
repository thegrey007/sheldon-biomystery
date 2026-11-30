# Sourced by every `bash -lc` the agent's shell runs, inside the sandbox.
#
# The sandbox's /tmp, and its default HOME of /tmp, are fresh per command, so
# anything installed there is gone by the next one. HOME moves into the
# workspace, which persists, and every installer's prefix follows it.
export PATH="/usr/local/bio/bin:$PATH"
if [ -n "${SHELDON_WORKSPACE:-}" ] && [ -d "$SHELDON_WORKSPACE" ]; then
    export HOME="$SHELDON_WORKSPACE/.home"
    export MAMBA_ROOT_PREFIX="$HOME/.micromamba"
    export CONDA_PKGS_DIRS="$HOME/.conda/pkgs"
    export PIP_CACHE_DIR="$HOME/.cache/pip"
    export R_LIBS_USER="$HOME/R/library"
    export PATH="$HOME/.local/bin:$PATH"
    mkdir -p "$HOME" "$R_LIBS_USER" 2>/dev/null || true
fi
