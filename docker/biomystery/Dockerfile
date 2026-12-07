# The environment BioMysteryBench runs in: Linux, so `benchmark_opts.isolate`
# has bubblewrap, plus the canonical bioinformatics tools upstream's container
# starts with. Built by docker/biomystery/run.sh; see its header.
#
# What the agent's sandbox can see is decided by sheldon.core.isolation:
# /usr and /etc read-only, its workspace, its problem's data. So the tools live
# under /usr/local/bio, where it can reach them, and the harness lives under
# /opt/harness, where it cannot.
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        bubblewrap tinyproxy python3 python3-venv ca-certificates curl wget git \
        unzip bzip2 xz-utils pigz procps less file jq \
    && rm -rf /var/lib/apt/lists/*

RUN arch="$(uname -m)"; case "$arch" in x86_64) plat=linux-64;; aarch64) plat=linux-aarch64;; esac; \
    curl -Ls "https://micro.mamba.pm/api/micromamba/${plat}/latest" | tar -xj -C /usr/local bin/micromamba

# A starting kit, not the whole field: the agent installs anything else into
# its workspace with micromamba, pip or R. Bioconda's linux-aarch64 coverage
# is partial, which is why this is an ARG -- trim it if a build cannot solve.
ARG BIO_TOOLS="python=3.12 samtools bcftools htslib bwa minimap2 bowtie2 blast seqkit \
    fastp bedtools salmon subread mash numpy pandas scipy scikit-learn statsmodels \
    matplotlib pysam biopython scanpy anndata r-base bioconductor-deseq2 \
    bioconductor-limma bioconductor-edger"
ENV MAMBA_ROOT_PREFIX=/usr/local/micromamba
RUN micromamba create -y -p /usr/local/bio -c conda-forge -c bioconda ${BIO_TOOLS} \
    && micromamba clean -a -y

# The harness: its own interpreter, outside everything the sandbox mounts.
COPY pyproject.toml /tmp/pyproject.toml
RUN python3 -m venv /opt/harness \
    && python3 -c "import tomllib; print('\n'.join(tomllib.load(open('/tmp/pyproject.toml','rb'))['project']['dependencies']))" \
       > /tmp/requirements.txt \
    && /opt/harness/bin/pip install --no-cache-dir -r /tmp/requirements.txt huggingface_hub

COPY docker/biomystery/profile.sh /etc/profile.d/50-sheldon-bio.sh
COPY docker/biomystery/tinyproxy.conf /etc/tinyproxy/biomystery.conf
COPY docker/biomystery/entrypoint.sh /usr/local/sbin/sheldon-entrypoint
RUN chmod 0755 /usr/local/sbin/sheldon-entrypoint

ENV PYTHONPATH=/work/sheldon PYTHONUNBUFFERED=1
WORKDIR /work/sheldon
ENTRYPOINT ["/usr/local/sbin/sheldon-entrypoint"]
