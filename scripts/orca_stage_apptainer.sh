#!/bin/bash
# What the apptainer stack backend (`stack_backend: apptainer`) needs, built
# once into one directory -- the `benchmark_opts.apptainer_images` of a run:
#
#   grafana.sif prometheus.sif jaeger.sif opensearch.sif   the four services
#   opensearch-config/config    OpenSearch's config tree (copied per stack)
#   grafana-plugins/            Grafana's OpenSearch datasource plugin
#   grafana-data/grafana.db     a migrated Grafana database (copied per stack)
#
# and, with a second argument, the telemetry itself: upstream's snapshot
# image unpacked into the directory `benchmark_opts.snapshot_cache` names
# (the demo source, the OpenSearch snapshot repository and the Prometheus
# snapshots). The image is large -- tens of GB -- and so is the result.
#
#   scripts/orca_stage_apptainer.sh <images dir> [<snapshot cache dir> [<snapshot names file>]]
#
# With a names file (one Prometheus snapshot name per line) only those
# Prometheus snapshots are copied; the OpenSearch repository is always whole.
# Steps already done are skipped, so the script can be rerun.
set -euo pipefail
IMAGES=$(mkdir -p "$1" && cd "$1" && pwd)
CACHE=${2:-}
NAMES=${3:-}
HERE=$(cd "$(dirname "$0")/.." && pwd)
STACK=$HERE/sheldon/benchmarks/orca_stack
SNAPSHOT_IMAGE=${ORCA_SNAPSHOT_IMAGE:-docker://orcabench/sre-otel-snapshot:data-0418-harbor-template}
WORK=${TMPDIR:-/tmp}/orca-stage-$USER
mkdir -p "$WORK/cache" "$WORK/tmp"
export APPTAINER_CACHEDIR=${APPTAINER_CACHEDIR:-$WORK/cache} APPTAINER_TMPDIR=${APPTAINER_TMPDIR:-$WORK/tmp}

cd "$IMAGES"
echo "== service images"
[ -f grafana.sif ] || apptainer pull grafana.sif docker://grafana/grafana:12.3.1
[ -f prometheus.sif ] || apptainer pull prometheus.sif docker://quay.io/prometheus/prometheus:v3.8.1
[ -f jaeger.sif ] || apptainer pull jaeger.sif docker://jaegertracing/jaeger:2.12.0
# The demo's OpenSearch image: upstream's 3.2.0 with the unused plugins removed
# (src/opensearch/Dockerfile in the demo). Security last: anomaly-detection
# extends it and blocks its removal until then. --ignore-fakeroot-command: the
# fakeroot helper can need a newer glibc than the image has; the root-mapped
# namespace alone is enough to write the image tree.
if [ ! -f opensearch.sif ]; then
    cat > opensearch.def <<'DEF'
Bootstrap: docker
From: opensearchproject/opensearch:3.2.0
%post
    for p in opensearch-security-analytics opensearch-alerting opensearch-anomaly-detection opensearch-asynchronous-search opensearch-cross-cluster-replication opensearch-custom-codecs opensearch-flow-framework opensearch-geospatial opensearch-neural-search opensearch-knn opensearch-ltr opensearch-skills opensearch-ml opensearch-notifications opensearch-notifications-core opensearch-observability opensearch-performance-analyzer opensearch-reports-scheduler opensearch-search-relevance opensearch-system-templates opensearch-ubi query-insights opensearch-security; do /usr/share/opensearch/bin/opensearch-plugin remove $p || true; done
DEF
    apptainer build --fakeroot --ignore-fakeroot-command opensearch.sif opensearch.def
fi

echo "== what each stack copies"
if [ ! -d opensearch-config/config ]; then
    mkdir -p opensearch-config
    apptainer exec opensearch.sif tar -C /usr/share/opensearch -cf - config | tar -x -C opensearch-config
fi
if [ ! -d grafana-plugins/grafana-opensearch-datasource ]; then
    mkdir -p grafana-plugins
    apptainer exec -B "$IMAGES/grafana-plugins:/var/lib/grafana/plugins" grafana.sif \
        grafana cli --homepath /usr/share/grafana --pluginsDir /var/lib/grafana/plugins \
        plugins install grafana-opensearch-datasource
fi
# Grafana run once on an empty data dir until healthy, so its migrated
# database can be copied into every stack instead of migrated by each.
if [ ! -f grafana-data/grafana.db ]; then
    SEED=$WORK/grafana-seed; rm -rf "$SEED"; mkdir -p "$SEED/data" "$SEED/prov"
    cp -r grafana-plugins "$SEED/data/plugins"
    cp -r "$STACK/grafana/provisioning/." "$SEED/prov/"
    PORT=${ORCA_SEED_PORT:-31900}
    # Started in its own session, so the whole of it can be stopped by group.
    # The seed directory is its working directory: apptainer mounts that.
    cd "$SEED"
    env -i PATH="$PATH" HOME="$HOME" \
        APPTAINERENV_GF_SERVER_HTTP_ADDR=127.0.0.1 APPTAINERENV_GF_SERVER_HTTP_PORT=$PORT \
        APPTAINERENV_GF_PATHS_DATA=/var/lib/grafana APPTAINERENV_GF_PATHS_LOGS=/var/lib/grafana/log \
        APPTAINERENV_GF_PATHS_PLUGINS=/var/lib/grafana/plugins \
        APPTAINERENV_GF_PATHS_PROVISIONING=/etc/grafana/provisioning \
        setsid apptainer exec --cleanenv \
            -B "$STACK/grafana/grafana.ini:/etc/grafana/grafana.ini:ro" \
            -B "$SEED/prov:/etc/grafana/provisioning:ro" -B "$SEED/data:/var/lib/grafana" \
            "$IMAGES/grafana.sif" /run.sh > "$SEED/grafana.log" 2>&1 < /dev/null &
    SEED_PID=$!
    cd "$IMAGES"
    stop_seed() { kill -TERM -- "-$SEED_PID" 2>/dev/null || kill -TERM "$SEED_PID" 2>/dev/null || true; }
    trap stop_seed EXIT
    code=000
    for _ in $(seq 1 200); do
        sleep 3
        code=$(curl -s -m 3 -o /dev/null -w "%{http_code}" "http://127.0.0.1:$PORT/api/health" || true)
        [ "$code" = 200 ] && break
        kill -0 "$SEED_PID" 2>/dev/null || break
    done
    sleep 5
    stop_seed
    wait "$SEED_PID" 2>/dev/null || true
    trap - EXIT
    [ "$code" = 200 ] || { echo "grafana did not become healthy; see $SEED/grafana.log" >&2; exit 1; }
    mkdir -p grafana-data && cp -a "$SEED/data/grafana.db" grafana-data/
    rm -rf "$SEED"
fi
ls -la "$IMAGES"

[ -n "$CACHE" ] || exit 0
echo "== telemetry: the snapshot image, unpacked"
mkdir -p "$CACHE/data/prometheus/snapshots"
[ -d "$WORK/snap/app" ] || apptainer build --sandbox "$WORK/snap" "$SNAPSHOT_IMAGE"
APP=$WORK/snap/app
rsync -a "$APP/opentelemetry-demo" "$CACHE/"
rsync -a "$APP/data/opensearch-repo-snapshots" "$CACHE/data/"
if [ -n "$NAMES" ]; then
    while read -r n; do
        [ -n "$n" ] || continue
        rsync -a "$APP/data/prometheus/snapshots/$n" "$CACHE/data/prometheus/snapshots/"
    done < "$NAMES"
else
    rsync -a "$APP/data/prometheus/snapshots/" "$CACHE/data/prometheus/snapshots/"
fi
du -sh "$CACHE"/data/*
echo "done; the unpacked image is still at $WORK/snap and can be removed"
