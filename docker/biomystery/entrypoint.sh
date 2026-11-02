#!/usr/bin/env bash
# Start the egress proxy, then hand the arguments to sheldon's CLI.
set -euo pipefail

domains=/work/sheldon/data/biomysterybench/allowed_domains.txt
filter=/etc/tinyproxy/biomystery.filter
if [ ! -f "$domains" ]; then
    echo "no $domains: run scripts/prepare_biomysterybench.py first" >&2
    exit 1
fi
# Upstream's list, plus the hosts its package indexes serve files from: pypi.org
# without files.pythonhosted.org is an index that can install nothing.
{ cat "$domains"; printf '%s\n' files.pythonhosted.org cloud.r-project.org; } \
    | grep -v '^\s*$' | sort -u \
    | sed -e 's/\./\\./g' -e 's/^/(^|\\.)/' -e 's/$/$/' > "$filter"
mkdir -p /var/log/tinyproxy
tinyproxy -c /etc/tinyproxy/biomystery.conf

exec /opt/harness/bin/python -m sheldon.cli "$@"
