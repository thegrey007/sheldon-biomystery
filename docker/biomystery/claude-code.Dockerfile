# The BioMysteryBench image plus the Claude Code CLI, so that Claude Code runs
# with the same tools, sandbox and network lock as the harness's own agents.
# Built by docker/biomystery/run.sh / run.ps1 when a Claude login is given.
#
# Node and the CLI go under /usr/local, which every sandbox sees read-only.
# On top of the egress layer (egress.Dockerfile), which is on top of the base image.
ARG BASE=sheldon-biomystery-batch-egress
FROM ${BASE}

ARG NODE_VERSION=24.22.2
ARG CLAUDE_CODE_VERSION=2.1.312
RUN arch="$(uname -m)"; case "$arch" in x86_64) plat=linux-x64;; aarch64) plat=linux-arm64;; esac; \
    curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-${plat}.tar.xz" \
      | tar -xJ -C /usr/local --strip-components=1 \
    && npm install -g --no-fund --no-audit "@anthropic-ai/claude-code@${CLAUDE_CODE_VERSION}" \
    && npm cache clean --force \
    && claude --version
