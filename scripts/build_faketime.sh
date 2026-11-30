#!/bin/bash
# Build libfaketime from source into $1 (no root needed), for
# `benchmark_opts.fake_clock`. Built with FAKE_STATELESS: without it every
# faked process opens a named semaphore in /dev/shm and exports
# FAKETIME_SHARED so its children share it; a shell that owned the name
# unlinks it on exit, and every later shell that inherited the name dies in
# the library's constructor ("sem_open failed and recreation attempts
# failed"). Stateless, nothing is shared and nothing can go stale.
#
#   scripts/build_faketime.sh <output dir>
set -euo pipefail
OUT=$1; mkdir -p "$OUT"; T=$(mktemp -d)
git clone -q --depth 1 --branch v0.9.10 https://github.com/wolfcw/libfaketime.git "$T/lft"
make -s -C "$T/lft/src" libfaketime.so.1 FAKETIME_COMPILE_CFLAGS=-DFAKE_STATELESS 2>&1 | grep -vE "^\s*$" | tail -2 || true
cp "$T/lft/src/libfaketime.so.1" "$OUT/"; rm -rf "$T"
LD_PRELOAD="$OUT/libfaketime.so.1" FAKETIME="@2026-04-19 20:39:00" date -u
# A stale shared name inherited from a parent must not kill the child.
LD_PRELOAD="$OUT/libfaketime.so.1" FAKETIME="@2026-04-19 20:39:00" FAKETIME_SHARED="/faketime_sem_1 /faketime_shm_1" bash -lc 'date -u' && echo "stateless: ok"
