# The BioMysteryBench image (Dockerfile, unchanged since the 61-62b runs) plus what the
# per-task egress proxy (`benchmark_opts.egress`, sheldon.core.egress) and the
# claude-cli runs need: socat, mitmproxy in a venv of its own, and pytest in the
# harness venv. A layer on top, so the base image and its tools stay the ones the
# frozen arms ran on. Built by docker/biomystery/run.sh / run.ps1 when a Claude
# login is given or SHELDON_EGRESS=1.
ARG BASE=sheldon-biomystery-batch
FROM ${BASE}

RUN apt-get update && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*
RUN /opt/harness/bin/pip install --no-cache-dir pytest pytest-asyncio

# The egress proxy, in a venv of its own so its pins cannot move the harness's.
# Its CA is made here and trusted image-wide; the key stays in /opt/egress-ca,
# which no sandbox mounts. See sheldon.core.egress.
ARG MITMPROXY_VERSION=12.3.1
RUN python3 -m venv /opt/egress \
    && /opt/egress/bin/pip install --no-cache-dir "mitmproxy==${MITMPROXY_VERSION}" \
    && (timeout 20 /opt/egress/bin/mitmdump --set confdir=/opt/egress-ca --listen-port 0 || true) \
    && test -s /opt/egress-ca/mitmproxy-ca-cert.pem \
    && chmod 0700 /opt/egress-ca \
    && cp /opt/egress-ca/mitmproxy-ca-cert.pem /usr/local/share/ca-certificates/sheldon-egress.crt \
    && update-ca-certificates
ENV PATH=/opt/harness/bin:/opt/egress/bin:$PATH

# The entrypoint as it is now (it finds the data under $SHELDON_DATA and starts the
# 127.0.0.1:8888 proxy only when the domain list is there).
COPY entrypoint.sh /usr/local/sbin/sheldon-entrypoint
RUN chmod 0755 /usr/local/sbin/sheldon-entrypoint
