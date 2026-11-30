#!/usr/bin/env bash
# Hand the arguments to sheldon's CLI. Each task's egress proxy is started by
# the runner (sheldon.core.egress), from that task's own allowed domains.
set -euo pipefail
exec /opt/harness/bin/python -m sheldon.cli "$@"
