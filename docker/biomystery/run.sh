#!/usr/bin/env bash
# Run sheldon inside the BioMysteryBench container. Arguments go to `sheldon`.
#
#   docker/biomystery/run.sh check -b biomysterybench
#   docker/biomystery/run.sh run -c configs/experiments/095_biomystery_sheldon_mixed10.yaml
#   docker/biomystery/run.sh report
#   REBUILD=1 docker/biomystery/run.sh ...      # after editing the Dockerfile
#
# The repository is mounted at /work/sheldon, so runs/, data/ and .env are the
# host's and code edits take effect without a rebuild. The LLM cache lives on a
# Docker volume rather than the bind mount: SQLite's WAL is unreliable across
# the macOS file-sharing layer.
#
# bubblewrap needs to make mount namespaces, which Docker's default seccomp and
# capability set forbid; the flags below allow exactly that much.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
image=sheldon-biomystery

if [ -n "${REBUILD:-}" ] || ! docker image inspect "$image" >/dev/null 2>&1; then
    docker build -t "$image" -f "$here/Dockerfile" "$repo"
fi

tty=()
[ -t 0 ] && [ -t 1 ] && tty=(-it)
# `${tty[@]+...}`: macOS's bash 3.2 calls an empty array unbound under `set -u`.
exec docker run --rm ${tty[@]+"${tty[@]}"} \
    --cap-add SYS_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
    -v "$repo":/work/sheldon \
    -v sheldon-biomystery-cache:/var/cache/sheldon \
    -e SHELDON_CACHE=/var/cache/sheldon/llm.db \
    "$image" "$@"
