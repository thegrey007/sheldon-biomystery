#!/usr/bin/env bash
# Start the container-wide proxy that `benchmark_opts.proxy: http://127.0.0.1:8888`
# points at (the 61-62b configs), then hand the arguments to sheldon's CLI. With
# `benchmark_opts.egress` each task gets its own proxy instead, started by the
# runner (sheldon.core.egress) inside the task's own network namespace.
set -euo pipefail

domains="${SHELDON_DATA:-/work/sheldon/data}/biomysterybench/allowed_domains.txt"
filter=/etc/tinyproxy/biomystery.filter
if [ -f "$domains" ]; then
    # Upstream's list, plus the hosts its package indexes serve files from: pypi.org
    # without files.pythonhosted.org is an index that can install nothing.
    { cat "$domains"; printf '%s\n' files.pythonhosted.org cloud.r-project.org; } \
        | grep -v '^\s*$' | sort -u \
        | sed -e 's/\./\\./g' -e 's/^/(^|\\.)/' -e 's/$/$/' > "$filter"
    mkdir -p /var/log/tinyproxy
    tinyproxy -c /etc/tinyproxy/biomystery.conf
else
    echo "no $domains: the 127.0.0.1:8888 proxy is not started (run scripts/prepare_biomysterybench.py)" >&2
fi

exec /opt/harness/bin/python -m sheldon.cli "$@"
